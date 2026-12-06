# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
import math, unittest
from calculations import *
class Checks(unittest.TestCase):
    def test_axes(self):
        a=geometry(0,0,10); self.assertAlmostEqual(a['x_ly'],10);self.assertAlmostEqual(a['y_ly'],0)
        b=geometry(90,0,10);self.assertAlmostEqual(b['y_ly'],10)
        c=geometry(0,90,10);self.assertAlmostEqual(c['z_ly'],10)
    def test_no_distance(self):self.assertNotIn('x_ly',geometry(10,20))
    def test_spin(self):
        a=spin(1,1e-15);self.assertAlmostEqual(a['b_dipole_g']/1e12,1.01192885,places=6);self.assertAlmostEqual(a['light_cylinder_km'],47713.4516,places=3)
    def test_limit(self):self.assertIn('upper',spin(1,1e-15,True)['spin_proxy_limit'])
    def test_field(self):self.assertEqual(dipole_equatorial_g(8,10,20),1)
if __name__=='__main__':unittest.main()
