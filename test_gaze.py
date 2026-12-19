import unittest
from manu.face import Face,pupil_box


class GazeTests(unittest.TestCase):
    def test_follow_and_dilate(self):
        face=Face()
        face.nextblink=face.nextlook=100
        face.tx,face.ty=-9,-4
        for i in range(20):left=face.update(i*.05,'idle')
        self.assertLess(left['pupil_x'],-4)
        self.assertLess(left['pupil_y'],-2)
        face.tx,face.ty=9,4
        for i in range(20,40):right=face.update(i*.05,'idle','surprise')
        self.assertGreater(right['pupil_x'],4)
        self.assertGreater(right['pupil_y'],2)
        self.assertGreater(right['radius'],left['radius']+1)
        for i in range(40,60):attention=face.update(i*.05,'listen')
        self.assertLess(abs(attention['pupil_x']),1)

    def test_bounds(self):
        for h in range(3,60):
            for x in (-7,0,7):
                for y in (-6,0,6):
                    box=pupil_box(dict(radius=8,pupil_x=x,pupil_y=y),40,32,31,h)
                    if h<11:self.assertIsNone(box);continue
                    a,b,c,d=box
                    self.assertTrue(25<a<c<55 and 32-h/2<b<d<32+h/2)
                    self.assertEqual(c-a,d-b)
