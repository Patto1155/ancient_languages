import json
import unittest
import numpy as np
from measure import HERE, CACHE, sweep, runs, read, BANDS
from register import ncc
from filters import descreen


class SurfaceTests(unittest.TestCase):
    def test_mask_cannot_vote(self):
        rng=np.random.default_rng(19)
        scene=rng.normal(size=(40,60))
        patch=scene[11:23,7:28].copy()
        mask=np.ones_like(patch)
        mask[2:8,4:7]=0
        patch[mask==0]=500
        score=ncc(scene,patch,mask)
        self.assertEqual(np.unravel_index(score.argmax(),score.shape),(11,7))
        self.assertAlmostEqual(score[11,7],1)
        self.assertAlmostEqual(ncc(-scene,patch,mask)[11,7],-1)

    def test_notch(self):
        y,x=np.indices((500,500))
        dots=np.cos(2*np.pi*(.218*x+.208*y))
        broad=np.cos(2*np.pi*.04*x)
        self.assertLess(np.std(descreen(dots)),1e-8)
        np.testing.assert_allclose(descreen(broad),broad,atol=1e-8)

    def test_ridges(self):
        self.assertEqual(runs([True,False,True]),2)
        blank=np.zeros((20,20))
        self.assertEqual(sweep(blank,(2,2,18,18))['split_settings'],0)
        blank[4:9,4:7]=1
        blank[4:9,12:15]=1
        blank[9:14,4:15]=1
        self.assertEqual(sweep(blank,(2,2,18,18))['split_settings'],8)

    def test_bands(self):
        data=json.loads((HERE/'measurements.json').read_text())
        p=read(CACHE/'plate-000.jpg').T[::-1]
        h=255-read(CACHE/'0651.jp2').T[:,::-1]
        for k,v in BANDS.items():
            actual=sweep(p if k.startswith('P') else h,v)
            self.assertEqual(actual['details'],data['bands'][k]['details'])
            self.assertEqual(actual['split_settings'],data['bands'][k]['jitter'][4])
