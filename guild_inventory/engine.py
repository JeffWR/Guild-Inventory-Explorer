from __future__ import annotations
from typing import Callable, Iterable, TypeVar, Any, Generator
from models import Item
from decorators import logged_query, validate_predicate
from abc_sources import InventorySource

T = TypeVar("T")
U = TypeVar("U")


class QueryEngine:
    """Query engine over a hierarchical inventory."

    The engine consumes an InventorySource and exposes the required API:
      - walk_items() -> Iterable[Item]
      - filter_items(pred) -> Iterable[Item]
      - map_items(fn) -> Iterable[T]
      - reduce_items(reducer, initial) -> U
      - find_item_by_sku(sku) -> Item | None  (must sort by SKU + binary search)
    """
    def __init__(self, source: InventorySource):
        self.source = source

    # --- Internal DFS traversal ---
    def _walk_node(self, node: Any) -> Generator[Item, None, None]:
        """Depth-first walk over the schema, yielding Item objects.

        Expected nesting:
          world(dict) -> regions[list] -> dungeons[list] -> rooms[list] -> chests[list]
          chest(dict) -> items[list[dict]]
        - Traverse dicts/lists only (ignore primitives).
        - When a dict contains "items", yield Item(...) for each item dict.
        - Recurse into keys: "regions", "dungeons", "rooms", "chests" if present.
        """
        if isinstance(node, dict):
            if "items" in node:
                for item_val in node["items"]:
                    yield Item(**item_val) # auto mapping

            for value in node.values():
                if isinstance(value, (dict, list)):
                    yield from self._walk_node(value)

        elif isinstance(node, list):
            for item_val in node:
                yield from self._walk_node(item_val)

    # --- Public API ---
    @logged_query
    def walk_items(self) -> Iterable[Item]:
        """Recursively yield all items in DFS order."""
        yield from self._walk_node(self.source.root())

    @validate_predicate
    def filter_items(self, pred: Callable[[Item], bool]) -> Iterable[Item]:
        """Yield items where pred(item) is True (predicate validated by decorator)."""
        for item in self.walk_items():
            if pred(item):
                yield item

    def map_items(self, fn: Callable[[Item], T]) -> Iterable[T]:
        """Yield fn(item) for each item."""
        for item in self.walk_items():
            yield fn(item)

    def reduce_items(self, reducer: Callable[[U, Item], U], initial: U) -> U:
        """Fold items with reducer(acc, item) starting from initial; return the final value."""
        acc = initial
        for item in self.walk_items():
            acc = reducer(acc,item)
        return acc

    def find_item_by_sku(self, sku: str) -> Item | None:
        """Flatten items, sort by sku, then binary search.

        Requirements:
        - Materialize items into a list.
        - Sort by .sku (string order).
        - Implement binary search (lo/hi/mid) to locate exact match.
        - Return the Item if found; otherwise None.
        """
        items = list(self.walk_items())
        sorted_items = sorted(items, key=lambda i: i.sku)
        lo, hi = 0, len(sorted_items) - 1
        while lo <= hi:
            mid = (hi - lo) // 2 + lo
            if sorted_items[mid].sku == sku:
                return sorted_items[mid]
            elif sorted_items[mid].sku < sku:
                lo = mid + 1
            else:
                hi = mid - 1
        return None

