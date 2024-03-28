"""Unit tests for bird physics, pipe movement, and collision detection."""

import unittest

import pygame

from flappybird.config import FLAP_STRENGTH, FPS, GRAVITY, PIPE_GAP, PIPE_SPEED
from flappybird.entities import Bird, Pipe


class TestBirdPhysics(unittest.TestCase):
    def setUp(self):
        pygame.init()

    def test_flap_sets_upward_velocity(self):
        bird = Bird(100, 300)
        bird.flap()
        self.assertEqual(bird.velocity, FLAP_STRENGTH)

    def test_gravity_accelerates_downward(self):
        bird = Bird(100, 300)
        bird.update(dt=1.0 / FPS)
        self.assertAlmostEqual(bird.velocity, GRAVITY)
        self.assertGreater(bird.y, 300.0)

    def test_delta_time_consistency(self):
        b_60 = Bird(100, 200)
        b_30 = Bird(100, 200)
        for _ in range(2):
            b_60.update(dt=1.0 / 60.0)
        b_30.update(dt=1.0 / 30.0)
        # Position and velocity both increase over the same elapsed wall time
        self.assertAlmostEqual(b_60.velocity, b_30.velocity, places=5)

    def test_forgiving_hitbox_smaller_than_rect(self):
        bird = Bird(100, 200)
        self.assertLess(bird.hitbox.width, bird.rect.width)
        self.assertLess(bird.hitbox.height, bird.rect.height)


class TestPipeCollisions(unittest.TestCase):
    def test_pipe_moves_with_speed_multiplier(self):
        pipe = Pipe(400, 200)
        pipe.update(speed_multiplier=1.5, dt=1.0 / FPS)
        self.assertAlmostEqual(pipe.x, 400.0 - PIPE_SPEED * 1.5)

    def test_gap_allows_bird_through(self):
        pipe = Pipe(100, 200)
        bird = Bird(110, 200 + PIPE_GAP // 2 - 10)
        self.assertFalse(pipe.collides_with(bird.hitbox))

    def test_pipe_cap_overhang_triggers_collision(self):
        pipe = Pipe(100, 200)
        # Place hitbox just inside the cap overhang (-10 px left of pipe body)
        cap_hitbox = pygame.Rect(92, 185, 8, 8)
        self.assertTrue(pipe.collides_with(cap_hitbox))

    def test_offscreen_check_accounts_for_cap(self):
        pipe = Pipe(-65, 200)
        self.assertFalse(pipe.is_off_screen())
        pipe.x = -75
        self.assertTrue(pipe.is_off_screen())


if __name__ == "__main__":
    unittest.main()
