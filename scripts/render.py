"""Composite only the chat and the rendered course, frame by frame."""
import json
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from qa import probe


def font(name, size):
    family, path = subprocess.check_output(
        ['fc-match', '-f', '%{family}|%{file}', name], text=True).split('|')
    if name not in family.split(','):
        raise RuntimeError('Missing font '+name)
    return ImageFont.truetype(path, size)


regular = font('Inter', 42)
emoji = font('Noto Color Emoji', 109)
blue = '#1389FF'
symbol = r'[\U0001f000-\U0001faff\u2300-\u23ff\u2500-\u27ff\u2b00-\u2bff\u2190-\u21ff©®™‼⁉〰〽㊗㊙]'
unit = symbol + r'\ufe0f?[\U0001f3fb-\U0001f3ff]?'
icons = re.compile(r'([#*0-9]\ufe0f?\u20e3|[🇦-🇿]{2}|' + unit +
                   '(?:\u200d' + unit + r')*(?:[\U000e0020-\U000e007e]+\U000e007f)?)')


def line(text, canvas=None, y=0):
    x = 25
    for i, part in enumerate(icons.split(text)):
        if i%2:
            if canvas:
                tile = Image.new('RGBA', (140,140))
                ImageDraw.Draw(tile).text((70,70), part, font=emoji, embedded_color=True, anchor='mm')
                canvas.alpha_composite(tile.resize((48,48), Image.Resampling.LANCZOS), (round(x),y))
            x += 48
        else:
            if canvas:
                ImageDraw.Draw(canvas).text((x,y+24), part, font=regular, anchor='lm')
            x += regular.getlength(part)
    return round(x-25)


def bubble(m, tail):
    rows = ['']
    for word in m['text'].split():
        trial = (rows[-1]+' '+word).strip()
        if line(word)>555:
            raise ValueError('Shorten word: '+word)
        if line(trial)>555:
            rows.append(word)
        else:
            rows[-1] = trial
    w, h = max(map(line,rows))+50, len(rows)*48+24
    img = Image.new('RGBA',(w+12,h))
    d = ImageDraw.Draw(img)
    color = '#262628' if m['side']=='in' else blue
    d.rounded_rectangle((0,0,w-1,h-1),34,color)
    if tail:
        # Two quadratic curves meet at the tapered tip.
        def curve(a, b, c):
            return [tuple(round((1-t)**2*u + 2*(1-t)*t*v + t*t*z)
                          for u,v,z in zip(a,b,c)) for t in (i/20 for i in range(21))]
        tip = (w+10,h-1)
        d.polygon(curve((w-1,h-34),(w-2,h-8),tip) +
                  curve(tip,(w-13,h-1),(w-29,h-14)) + [(w-27,h-35)], color)
    if m['side']=='in':
        img = ImageOps.mirror(img)
    text = Image.new('RGBA',(w,h))
    for i, row in enumerate(rows):
        line(row,text,12+i*48)
    img.alpha_composite(text,(12 if m['side']=='in' else 0,0))
    return img


def header(img, name):
    d = ImageDraw.Draw(img)
    d.rectangle((0,0,885,159),'#19191b')
    d.line([(56,55),(32,80),(56,105)],blue,7)
    d.rounded_rectangle((796,62,842,95),8,outline=blue,width=5)
    d.line([(843,73),(864,62),(864,95),(843,84)],blue,5)
    d.ellipse((408,16,478,86),'#88888c')
    d.ellipse((431,27,455,51),'white')
    d.pieslice((420,55,466,91),180,360,'white')
    d.text((443,118),name+' ›',font=font('Inter',24),anchor='mm',fill='white')


def panels(folder, story):
    messages = story['messages']
    photo = ImageOps.fit(ImageOps.exif_transpose(Image.open(folder/'photo.jpg')).convert('RGB'),(558,558))
    mask = Image.new('L',photo.size)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,557,557),34,255)
    photo.putalpha(mask)
    start = 0
    for i, m in enumerate(messages):
        side = m['side']
        if i==0 or m.get('photo') or i-start>=5:
            start = i
        while True:
            group = messages[start:i+1]
            top = 222 if not start else 338 if group[0].get('photo') else 454
            y = (160 if not start else 0)+18
            items = []
            for k, msg in enumerate(group):
                if k:
                    y += 8 if msg['side']==group[k-1]['side'] else 14
                if msg.get('photo'):
                    items.append((photo,33 if msg['side']=='in' else 295,y))
                    y += 566
                b = bubble(msg,k==len(group)-1 or msg['side']!=group[k+1]['side'])
                items.append((b,21 if msg['side']=='in' else 853-b.width,y))
                y += b.height
            if top+y+18 < 1400:
                break
            if start==i:
                raise ValueError('Shorten message '+str(i))
            start = i
        panel = Image.new('RGB',(886,y+18))
        if start==0:
            header(panel,story['contact'])
        for b,x,y in items[:-1]:
            panel.paste(b,(x,y),b)
        b,x,y = items[-1]
        variants = []
        for shift in [9,4,1,0] if i else [0]:
            frame = panel.copy()
            frame.paste(b,(x+(-shift if side=='in' else shift),y),b)
            variants.append(frame)
        yield top,variants


def render(folder):
    story = json.loads((folder/'story.json').read_text())
    starts = [round(t*30) for t in json.loads((folder/'cues.json').read_text())['times']]
    master = folder/'master.m4a'
    duration = float(probe(master, '-show_format')['format']['duration'])
    if abs(story['frames']-30*duration)>.6 or len(starts)!=len(story['messages']) or starts[0]!=0:
        raise ValueError('Check frames and reviewed cues')
    panels_iter = panels(folder,story)
    cmd = ['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920',
           '-framerate','30','-i','-','-i',str(master),'-c:a','copy','-c:v','libx264',
           '-pix_fmt','yuv420p','-crf','17','-preset','fast','-movflags','+faststart',
           str(folder/'short.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        i = -1
        for n in range(story['frames']):
            if i+1<len(starts) and n==starts[i+1]:
                top,variants = next(panels_iter)
                i += 1
            bg = Image.open(folder/'world'/f'{n+1:04}.png').convert('RGB')
            if bg.size!=(1080,1920):
                raise ValueError('Wrong background size')
            bg.paste(variants[min(n-starts[i],len(variants)-1)],(97,top))
            proc.stdin.write(bg.tobytes())
    if proc.returncode or i!=len(starts)-1:
        raise RuntimeError('Incomplete render')


if __name__=='__main__':
    render(Path(sys.argv[1]))
