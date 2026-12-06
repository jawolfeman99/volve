"""Oh wildcard.

o  - matches any single value that is not None
*o - (unpacked) matches a run of zero or more non-None values inside an Agex
"""


class Oh:
    __hash__ = object.__hash__

    def __eq__(self, other):
        return other is not None

    def __ne__(self, other):
        return other is None

    def __getitem__(self, items):
        # o[1, 2, 3] builds an Agex array pattern
        from .agex import Agex
        if not isinstance(items, tuple):
            items = (items,)
        return Agex(items)

    # Overload unpacking
    def __iter__(self):
        yield Ohs()

    def __repr__(self):
        return "o"


class Ohs:
    """Variable-length wildcard produced by unpacking `*o`."""
    def __repr__(self):
        return "*o"
