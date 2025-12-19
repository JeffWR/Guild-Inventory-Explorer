from __future__ import annotations
import argparse
from abc_sources import JSONInventorySource
from engine import QueryEngine
from models import Item


def _fmt_item(i: Item) -> str:
    """Format a single Item for CLI output."""
    return f"{i.sku:12} | {i.rarity:7} | {i.qty:3} | {i.base_price:8.2f} | {i.name}"


def cmd_list(args: argparse.Namespace) -> int:
    """List items, optionally filtering by rarity."""
    src = JSONInventorySource(args.data)
    eng = QueryEngine(src)

    if args.rarity:
        items = eng.filter_items(lambda x: x.rarity == args.rarity)
    else:
        items = eng.walk_items()

    for item in items:
        print(_fmt_item(item))
    return 0

def cmd_find(args: argparse.Namespace) -> int:
    """Find an item by SKU using binary search."""
    src = JSONInventorySource(args.data)
    eng = QueryEngine(src)
    item = eng.find_item_by_sku(args.sku)
    if item:
        print(_fmt_item(item))
        return 0
    else:
        print("Not found")
        return 1


def cmd_value(args: argparse.Namespace) -> int:
    """Compute total value (qty * base_price), optionally by rarity."""
    src = JSONInventorySource(args.data)
    eng = QueryEngine(src)

    if args.rarity:
        items = eng.filter_items(lambda x: x.rarity == args.rarity)
    else:
        items = eng.walk_items()
    total_value = 0.0
    for item in items:
        total_value += item.qty * item.base_price
    print(f"{total_value:.2f}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="guild", description="Guild Inventory CLI (starter)")
    parser.add_argument("data", help="Path to JSON data file (e.g., data/sample_small.json)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List items (optionally filter by rarity)")
    p_list.add_argument("--rarity", help="Filter by rarity")
    p_list.set_defaults(func=cmd_list)

    p_find = sub.add_parser("find", help="Find an item by SKU")
    p_find.add_argument("--sku", required=True, help="SKU to search for")
    p_find.set_defaults(func=cmd_find)

    p_value = sub.add_parser("value", help="Compute total inventory value")
    p_value.add_argument("--rarity", help="Only include items of this rarity")
    p_value.set_defaults(func=cmd_value)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
