"""One continuous dialogue recording -> reviewed turn cues and mastered mix."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from qa import measure

SR = 48000


def align(x, lines):
    # Optimize a monotone path over 10 ms energy valleys. Character counts
    # provide a weak duration prior, never a fallback clock.
    blocks = x[:len(x)//480*480].reshape(-1, 480)
    rms = np.sqrt((blocks**2).mean(axis=1))
    ref = np.percentile(rms, 95)
    active = np.flatnonzero(rms > ref*.09)
    if ref < .0001 or len(active) == 0:
        raise ValueError('No usable dialogue')
    quiet = rms < ref*.12
    starts = np.flatnonzero(~quiet[1:] & quiet[:-1])+1
    starts = [int(s) for s in starts if active[0]+20 < s < active[-1]-20
              and rms[s:s+10].max() > ref*.16]
    candidates = np.array([active[0], *starts, active[-1]+1])
    energy = np.array([rms[max(0,s-6):s].mean() if s else 0 for s in candidates])
    weights = np.array([4+len(m['text']) for m in lines])
    costs = np.full(len(candidates), np.inf)
    costs[0] = 0
    history = []
    for expected in weights/weights.sum()*(active[-1]-active[0]+1):
        dt = candidates[:, None] - candidates[None, :]
        score = costs[None, :] + (np.log(np.maximum(dt, 1)/expected)/.43)**2
        score[dt < 22] = np.inf
        history.append(score.argmin(axis=1))
        costs = score.min(axis=1) + 12*energy/ref
    if not np.isfinite(costs[-1]):
        raise ValueError('Insufficient speech boundaries. Re-record with clearer pauses.')
    j = len(candidates)-1
    times = []
    for row in reversed(history):
        j = row[j]
        times.append(float(candidates[j])/100)
    return times[::-1]


def main(folder, speed, review):
    story = json.loads((folder/'story.json').read_text())
    lines = story['messages']
    if not 1 <= speed <= 1.18:
        raise ValueError('Speed must be between 1 and 1.18')
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(folder/'dialogue.wav'),
                                   '-af', f'atempo={speed}' if speed != 1 else 'anull',
                                   '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'])
    x = np.frombuffer(raw, '<f4').copy()
    cue = folder/'cues.json'
    if not review:
        times = align(x, lines)
        cue.write_text(json.dumps(dict(speed=speed, times=times), indent=2))
        print('Review cues against the recording at playback speed', speed)
        return
    data = json.loads(cue.read_text())
    ts = data['times']
    if data['speed'] != speed or len(ts) != len(lines) or not 0 <= ts[0] <= .3 or not (
            all(y-x >= .14 for x, y in zip(ts, ts[1:])) and ts[-1] < len(x)/SR):
        raise ValueError('Check cue count, opening silence, speed and turn order')
    ts[0] = 0
    cue.write_text(json.dumps(data, indent=2))
    x = np.pad(x, (0, 1600*(-(-len(x)//1600))-len(x)))
    if not 48 <= len(x)/SR <= 62:
        raise ValueError('Adjust performance or tempo and realign')
    t = np.arange(4320)/SR
    for s, m in zip(ts, lines):
        pos = round(s*30)*1600
        freq = 480 if m['side'] == 'in' else 760
        pop = np.sin(2*np.pi*freq*(t+3*t*t))
        if m.get('photo'):
            pop += .7*np.sin(2*np.pi*1100*t)
        pop *= np.exp(-55*t)*np.minimum(1, t*700)*np.sqrt(np.mean(x*x))*.6
        x[pos:pos+len(t)] += pop[:len(x)-pos]
    mix = folder/'mix.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1',
                    '-i','-','-c:a','pcm_f32le',str(mix)], input=x.tobytes(), check=True)
    gain = -15-measure(mix)[0]
    ceiling = -2.1
    for _ in range(5):
        chain = f'volume={gain}dB,aresample=192000,alimiter=limit={10**(ceiling/20)}:level=false:latency=true,aresample=48000'
        dest = folder/'master.m4a'
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(mix),'-af',chain,
                        '-c:a','aac','-b:a','160k',str(dest)],check=True)
        loud, peak = measure(dest)
        if abs(loud+15) <= .15 and peak <= -1.5:
            print('Frames', len(x)//1600, 'LUFS', loud, 'dBTP', peak)
            return
        gain += -15-loud
        if peak > -1.5:
            ceiling -= peak+1.8
    raise ValueError('Rebalance source and retry')


if __name__ == '__main__':
    main(Path(sys.argv[1]), float(sys.argv[2]), '--mix' in sys.argv)
