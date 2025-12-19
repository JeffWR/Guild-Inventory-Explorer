class QueryValidationError(Exception):
    """Raised when a predicate used in filter_items does not return a bool."""
    pass
