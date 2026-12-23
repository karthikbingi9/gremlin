"""Inspect the actual encoded file. A technical pass still requires human review."""
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
import numpy as np


def probe(path, *args):
    return json.loads(subprocess.check_output(
        ['ffprobe', '-v', 'error', *args, '-of', 'json', str(path)]))


def measure(path):
    data = subprocess.run(['ffmpeg', '-nostdin', '-i', str(path), '-vn', '-af',
                           'loudnorm=I=-15:TP=-1.5:print_format=json',
                           '-f', 'null', '-'], capture_output=True, text=True, check=True)
    stats = json.loads(data.stderr[data.stderr.rindex('{'):].split('}')[0] + '}')
    return float(stats['input_i']), float(stats['input_tp'])


def check(path, out):
    out.mkdir(exist_ok=True, parents=True)
    info = probe(path, '-show_streams', '-show_format')
    v, = [s for s in info['streams'] if s['codec_type'] == 'video']
    a, = [s for s in info['streams'] if s['codec_type'] == 'audio']
    pts = sorted(int(p['pts']) for p in probe(
        path, '-select_streams', 'v', '-show_entries', 'packet=pts')['packets'])
    step = Fraction(v['time_base']) * 30
    sec = float(info['format']['duration'])
    loud, peak = measure(path)
    tests = {
        'mp4': path.suffix.lower() == '.mp4' and 'mp4' in info['format']['format_name'],
        'video': (v['width'], v['height'], v['codec_name'], v['pix_fmt']) ==
                 (1080, 1920, 'h264', 'yuv420p'),
        'cfr': pts[0] == 0 and Fraction(v['avg_frame_rate']) == 30 and
               all((y-x)*step == 1 for x, y in zip(pts, pts[1:])),
        'duration': 45 <= sec <= 65,
        'target': 48 <= sec <= 62,
        'sync': abs(float(a['duration']) - float(v['duration'])) < .05
                and abs(float(a['start_time'])) < .034,
        'audio': (a['codec_name'], a['sample_rate'], a['channels']) == ('aac', '48000', 1),
        'rate': abs(int(a['bit_rate']) - 160000) <= 8000,
        'loudness': abs(loud + 15) <= .2,
        'peak': peak <= -1.5,
    }
    indices = sorted({0, 1, 3, len(pts)-1, *(len(pts)*i//6 for i in range(1, 6))})
    select = '+'.join('eq(n\\,%d)' % i for i in indices)
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-y', '-i', str(path),
                    '-vf', 'select='+select, '-fps_mode', 'vfr', '-frames:v',
                    str(len(indices)), str(out/'frame-%02d.png')], check=True)
    from PIL import Image
    frames = [np.asarray(Image.open(out/('frame-%02d.png' % i)).convert('L'))
              for i in range(1, len(indices)+1)]
    tests['visible'] = all(np.percentile(f, 95) > 25 for f in frames)
    tests['movement'] = all(np.abs(x[1450:].astype(float)-y[1450:]).mean() > 1
                            for x, y in zip(frames[3:], frames[4:]))
    report = dict(seconds=sec, lufs=loud, dBTP=peak, bps=int(a['bit_rate']),
                  frames=indices, checks={k: bool(t) for k, t in tests.items()},
                  technical_pass=all(tests.values()))
    (out/'report.json').write_text(json.dumps(report, indent=2))
    return report


if __name__ == '__main__':
    passed = True
    for arg in sys.argv[1:]:
        p = Path(arg)
        result = check(p, p.with_suffix('.qa'))
        print(p, result, flush=True)
        passed &= result['technical_pass']
    sys.exit(0 if passed and sys.argv[1:] else 1)
