"""Nested (tree/JSON) indexing: Indexer, IndexPath, MultiDimensional.

    J = MultiDimensional(data)
    J['item', 0, 'name']                 # plain path; a missing key/index raises
    J['item', :, 'name']                 # slice fans out (on a dict: over its values)
    J['item', :, ['name', ('a', 'b')]]   # list = parallel picks; missing ones give None
    J['item', _['score'] >= 50, 'name']  # filter: on a list keeps matching elements
    J['beings', {'humans'}, 'name']      # {key} = optional; missing gives None
"""

# TODO: Make _ be a universal lambda instance
# lambda x: x + 2 <=> _ + 2 <=> {_: _+2}


class Indexer:
    """`_[a, b, c]` builds an IndexPath for the path (a, b, c)."""
    def __getitem__(self, path):
        if not isinstance(path, tuple):
            path = (path,)
        return IndexPath(path)


class IndexPath:
    """A path into nested data, optionally with a condition on the value found there.

    Comparisons build a filter: `_['age'] >= 18`. Use `.contains(item)` for
    membership, because Python coerces the result of `in` to a bool.
    """
    __hash__ = object.__hash__

    def __init__(self, path, condition=None, desc=None):
        self.path = path
        self.condition = condition
        self._desc = desc

    def _where(self, condition, desc):
        return IndexPath(self.path, condition=condition, desc=desc)

    def __eq__(self, other):  # type: ignore[override]
        return self._where(lambda x: x == other, f"== {other!r}")

    def __ne__(self, other):  # type: ignore[override]
        return self._where(lambda x: x != other, f"!= {other!r}")

    def __lt__(self, other):
        return self._where(lambda x: x < other, f"< {other!r}")

    def __le__(self, other):
        return self._where(lambda x: x <= other, f"<= {other!r}")

    def __gt__(self, other):
        return self._where(lambda x: x > other, f"> {other!r}")

    def __ge__(self, other):
        return self._where(lambda x: x >= other, f">= {other!r}")

    def contains(self, item):
        return self._where(lambda x: item in x, f"contains {item!r}")

    def __bool__(self):
        raise TypeError(
            f"The truth value of {self!r} is ambiguous; use it inside "
            "MultiDimensional indexing, e.g. J[:, _['age'] >= 18]. "
            "For membership use _[...].contains(item), not `in`."
        )

    def __repr__(self):
        path = ", ".join(repr(p) for p in self.path)
        return f"_[{path}]" + (f" {self._desc}" if self._desc else "")


_ = Indexer()

_SKIP = object()  # marks an element removed by a filter
_LOOKUP_ERRORS = (KeyError, IndexError, TypeError)


class MultiDimensional:
    def __init__(self, data):
        self.data = data

    def __getitem__(self, indices):
        if not isinstance(indices, tuple):
            indices = (indices,)
        result = self._get(self.data, indices)
        return None if result is _SKIP else result

    def _get(self, data, indices):
        if not indices:
            return data
        head, tail = indices[0], indices[1:]

        # Slice: fan out over list items (or dict values)
        if isinstance(head, slice):
            items = list(data.values()) if isinstance(data, dict) else data
            return self._map(items[head], tail)

        # List: parallel picks, each lenient (missing -> None)
        if isinstance(head, list):
            return [self._pick(data, h, tail) for h in head]

        if isinstance(head, IndexPath):
            # Plain IndexPath: deep index along its path
            if head.condition is None:
                return self._get(self._get(data, head.path), tail)
            # Filter on a list: keep matching elements
            if isinstance(data, list):
                return self._map([x for x in data if self._matches(x, head)], tail)
            # Filter on a single value: keep it or drop it
            return self._get(data, tail) if self._matches(data, head) else _SKIP

        # Optional key {key}: missing gives None instead of raising
        if isinstance(head, (set, frozenset)):
            if len(head) != 1:
                raise ValueError(f"Optional index must hold exactly one key, got {head!r}")
            (key,) = head
            try:
                sub = data[key]
            except _LOOKUP_ERRORS:
                return None
            return self._get(sub, tail)

        # Single key or index: strict
        return self._get(data[head], tail)

    def _map(self, items, tail):
        results = (self._get(item, tail) for item in items)
        return [r for r in results if r is not _SKIP]

    def _pick(self, data, h, tail):
        path = h + tail if isinstance(h, tuple) else (h,) + tail
        try:
            result = self._get(data, path)
        except _LOOKUP_ERRORS:
            return None
        return None if result is _SKIP else result

    def _matches(self, data, index_path):
        try:
            value = self._get(data, index_path.path)
            return bool(index_path.condition(value))
        except _LOOKUP_ERRORS:
            return False
