"""Unit tests for visual effects, background cycles, ground scroll, and popups."""

import unittest

from flappybird.background import SkyCycle, lerp_color
from flappybird.entities import Ground
from flappybird.particles import ParticleSystem, ScorePopup


class TestEffects(unittest.TestCase):
    def test_lerp_color_clamps_and_interpolates(self):
        self.assertEqual(lerp_color((0, 0, 0), (100, 200, 50), 0.5), (50, 100, 25))
        self.assertEqual(lerp_color((10, 20, 30), (100, 200, 50), -1.0), (10, 20, 30))
        self.assertEqual(lerp_color((10, 20, 30), (100, 200, 50), 2.0), (100, 200, 50))

    def test_sky_cycle_transitions_day_to_night(self):
        sky = SkyCycle()
        day_color, day_night = sky.get_sky_state(0)
        night_color, night_factor = sky.get_sky_state(20)
        self.assertEqual(day_night, 0.0)
        self.assertAlmostEqual(night_factor, 1.0)
        self.assertNotEqual(day_color, night_color)

    def test_particle_system_emits_and_expires(self):
        ps = ParticleSystem(max_particles=20)
        ps.emit_flap(100, 200)
        self.assertGreater(len(ps.particles), 0)
        ps.emit_burst(100, 200, count=25)
        self.assertEqual(len(ps.particles), 20)
        for _ in range(30):
            ps.update(0.05)
        self.assertEqual(len(ps.particles), 0)

    def test_score_popup_rises_and_expires(self):
        popup = ScorePopup(100, 200, "+1", lifetime=0.5)
        popup.update(0.25)
        self.assertTrue(popup.alive)
        self.assertLess(popup.y, 200.0)
        popup.update(0.3)
        self.assertFalse(popup.alive)

    def test_ground_scroll_wraps_within_tile_width(self):
        ground = Ground(tile_width=40)
        for _ in range(50):
            ground.update(speed_multiplier=1.5, dt=1.0 / 60.0)
        self.assertGreaterEqual(ground.offset, 0.0)
        self.assertLess(ground.offset, 40.0)


if __name__ == "__main__":
    unittest.main()
