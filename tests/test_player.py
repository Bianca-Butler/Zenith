import unittest
from src.player import Player
from src.config import STARTING_ELEVATION, MOUNTAIN_HEIGHT


class TestPlayer(unittest.TestCase):

    def setUp(self):
        # Create a fresh Player object before each test.
        self.player = Player()

    # P01 - Verify the player's initial elevation.
    def test_initial_elevation(self):
        self.assertEqual(
            self.player.getElevation(),
            STARTING_ELEVATION
        )

    # P02 - Verify that elevation rewards accumulate correctly.
    def test_elevation_increase(self):
        self.player.increaseElevation(100, MOUNTAIN_HEIGHT)
        self.assertEqual(self.player.getElevation(), 100)

        self.player.increaseElevation(300, MOUNTAIN_HEIGHT)
        self.assertEqual(self.player.getElevation(), 400)

        self.player.increaseElevation(500, MOUNTAIN_HEIGHT)
        self.assertEqual(self.player.getElevation(), 900)

    # P03 - Verify that elevation cannot exceed the summit.
    def test_summit_elevation_cap(self):
        self.player.increaseElevation(2300, MOUNTAIN_HEIGHT)
        self.player.increaseElevation(500, MOUNTAIN_HEIGHT)

        self.assertEqual(
            self.player.getElevation(),
            MOUNTAIN_HEIGHT
        )

        # Additional rewards should not exceed the summit.
        self.player.increaseElevation(500, MOUNTAIN_HEIGHT)
        self.assertEqual(
            self.player.getElevation(),
            MOUNTAIN_HEIGHT
        )

    # P04 - Verify that negative and zero rewards do not reduce elevation.
    def test_negative_elevation(self):
        self.player.increaseElevation(-100, MOUNTAIN_HEIGHT)
        self.assertEqual(
            self.player.getElevation(),
            STARTING_ELEVATION
        )

        self.player.increaseElevation(1000, MOUNTAIN_HEIGHT)

        self.player.increaseElevation(-300, MOUNTAIN_HEIGHT)
        self.assertEqual(self.player.getElevation(), 1000)

        self.player.increaseElevation(0, MOUNTAIN_HEIGHT)
        self.assertEqual(self.player.getElevation(), 1000)

    # P05 - Verify that elevation resets for a new expedition.
    def test_elevation_reset(self):
        self.player.increaseElevation(1500, MOUNTAIN_HEIGHT)
        self.player.resetElevation()

        self.assertEqual(
            self.player.getElevation(),
            STARTING_ELEVATION
        )