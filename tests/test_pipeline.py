from pathlib import Path
import sys
import tempfile
import unittest
import numpy as np
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audio import align
from batch import BIOMES, validate
from render import panels


def fixture(i):
    return dict(contact=f'A{i}', sender=f'B{i}', premise=str(i), relationship=str(i),
                seed=i, variant=i//6, look=str(i), biome=sorted(BIOMES)[i%6], titles=['a','b','c'],
                description='A test.',tags=['#a','#b','#c','#d','#e'],
                messages=[dict(side='in' if j%2 else 'out',photo=j==0,
                               text='You really bought six chairs today? 😭') for j in range(30)])


class Pipeline(unittest.TestCase):
    def test_batch(self):
        for count in (5,10):
            stories = [fixture(i) for i in range(count)]
            validate(stories,count)
            stories[1]['seed']=0
            with self.assertRaises(ValueError):
                validate(stories,count)

    def test_irregular(self):
        x = np.repeat([0,1,0,1,0,1,0],np.array([3,65,15,125,10,62,10])*480)
        self.assertEqual(align(x,[dict(text='ok')]*3),[.03,.83,2.18])
        with self.assertRaises(ValueError):
            align(np.zeros(48000),[dict(text='ok')])

    def test_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            Image.new('RGB',(600,600),'red').save(p/'photo.jpg')
            story=fixture(0)
            story['messages'][0]['photo']=False
            story['messages'][5]['photo']=True
            tops=set()
            for i,(top,frames) in enumerate(panels(p,story)):
                tops.add(top)
                self.assertEqual(len(frames),4 if i else 1)
                self.assertEqual(frames[-1].width,886)
                self.assertLess(top+frames[-1].height,1400)
            self.assertEqual(tops,{222,338,454})
