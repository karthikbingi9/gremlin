"""Preflight private story folders before generating media."""
import json
import re
import sys
from pathlib import Path

BIOMES = {'emerald canyon','cherry blossom','frost peaks','lava ruins','golden mesa','sky islands'}


def validate(stories, count):
    if count not in (5,10) or len(stories)!=count:
        raise ValueError('Expected exactly 5 or 10 stories matching the order')
    seen = set()
    for i, s in enumerate(stories,1):
        def require(condition, field):
            if not condition:
                raise ValueError(f'Story {i}: check {field}')

        for field in ['contact','sender','premise','relationship','seed','look']:
            value = str(s[field]).strip().casefold()
            key = ('name' if field in ('contact','sender') else field, value)
            require(value and key not in seen,field)
            seen.add(key)
        require(isinstance(s['seed'],int) and s['biome'] in BIOMES,'seed or biome')
        course = (s['biome'],s.get('variant',0))
        require(course[1] in (0,1) and course not in seen,'unique biome and variant')
        seen.add(course)
        msgs = s['messages']
        require(28<=len(msgs)<=42 and {m['side'] for m in msgs}=={'in','out'},'turns')
        require(sum(bool(m.get('photo')) for m in msgs)==1,'one attachment')
        require(all(m['text'].strip() for m in msgs),'empty turn')
        words = sum(len(re.findall(r"\w+(?:['’]\w+)*",m.get('spoken',m['text']))) for m in msgs)
        require(160<=words<=210,'spoken words')
        require(len(s['titles'])==3 and len({t.strip().casefold() for t in s['titles'] if t.strip()})==3,'titles')
        require(s['description'].strip() and len(s['tags'])==len(set(s['tags']))==5 and
                all(re.fullmatch(r'#\w+',t) for t in s['tags']),'description or tags')
    if len({s['biome'] for s in stories})<min(count,6):
        raise ValueError('Use distinct biomes before repeating')


if __name__=='__main__':
    paths = sorted(Path(sys.argv[1]).glob('*/story.json'))
    validate([json.loads(p.read_text()) for p in paths],int(sys.argv[2]))
    print('Validated',len(paths),'story files')
