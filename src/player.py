# Author: Bianca Butler
# Date: December 15, 2026

from src.config import STARTING_ELEVATION

# Represents the player and manages elevation throughout an expedition.
class Player:

    # Initialize the player at the configured starting elevation.
    def __init__(self) -> None:
        self._elevation = STARTING_ELEVATION

    # Getter
    def getElevation(self) -> int:
        return self._elevation

    # Mutators
    def increaseElevation(self, meters: int, mountainHeight: int) -> None:
        if meters < 0: # Ignore negative rewards to prevent elevation loss.
            return

        self._elevation += meters # Increase the player's elevation by the awarded number of meters.
        self._elevation = min(self._elevation, mountainHeight) # Cap the player's elevation at the mountain's summit.

    # Reset the player's elevation for a new expedition.
    def resetElevation(self) -> None:
        self._elevation = STARTING_ELEVATION