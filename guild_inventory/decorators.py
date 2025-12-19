from __future__ import annotations
from functools import wraps
from typing import Iterable, Callable, Any
from errors import QueryValidationError

def logged_query(fn: Callable[..., Iterable]):
    """Decorator: print the function name and the number of items produced."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        result = fn(*args, **kwargs)
        def counting_generator():
            cnt = 0
            for item in result:
                cnt += 1
                yield item
            print(f"{fn.__name__} returned {cnt} items")
        return counting_generator()
    return wrapper


def validate_predicate(fn: Callable[..., Iterable]):
    """Decorator: ensure the provided predicate returns a bool.

    Used on filter_items(pred). If pred(item) is not a bool, raise QueryValidationError.
    Hint: wrap/guard the call to pred(item) during iteration, not up-front,
    so the function remains lazy.
    """
    @wraps(fn)
    def wrapper(self, pred: Callable[[Any], bool], *args, **kwargs):
        if not callable(pred):
            raise QueryValidationError("pred must be callable")
        def validated_pred(item):
            result = pred(item)
            if not isinstance(result, bool):
                raise QueryValidationError("Predicate must return bool")
            return result
        return fn(self, validated_pred, *args, **kwargs)
    return wrapper
