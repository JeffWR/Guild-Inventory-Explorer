from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any
import json #use to load file and detect json Error

class InventorySource(ABC):
    @abstractmethod
    def root(self) -> Any:
        """Return the root node of the inventory tree."""
        pass

    @abstractmethod
    def version(self) -> int | str:
        """Return the version of the inventory schema."""
        pass

class JSONInventorySource(InventorySource):
    """Loads an inventory JSON file and exposes its root node.

    Expected keys (nested): world -> regions -> dungeons -> rooms -> chests -> items
    This class should NOT validate the entire schema; keep it light-weight.
    """
    def __init__(self, path: str):
        try:
            with open(path, "r") as file:
                self._data = json.load(file)
        except FileNotFoundError:
            print(f"Error: file not found: {path}")
        except json.JSONDecodeError:
            print(f"Error: invalid JSON in {path}")

        self._version = self._data.get("version", 1)

    def root(self) -> Any:
        return self._data

    def version(self) -> int | str:
        return self._version
