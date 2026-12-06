"""Nested (tree/JSON) indexing: Indexer, IndexPath, MultiDimensional."""

# TODO: Make _ be a universal lambda instance
# lambda x: x + 2 <=> _ + 2 <=> {_: _+2}
class Indexer:
    # Turns indices into a tuple (if not already)
    # X[0] => X[(0,)]
    def __getitem__(self, path):
        if not isinstance(path, tuple):
            path = (path,)
        return IndexPath(path)
class IndexPath:
    def __init__(self, path, condition=None):
        self.path = path
        self.condition = condition
    def __eq__(self, other):
        # Return a new IndexPath with a condition
        return IndexPath(self.path, condition=lambda x: x == other)
    
    def __ne__(self, other):
        return IndexPath(self.path, condition=lambda x: x != other)
    
    def __lt__(self, other):
        return IndexPath(self.path, condition=lambda x: x > other)
    
    def __contains__(self, item):
        return IndexPath(self.path, condition=lambda x: item in x)
_ = Indexer()


class MultiDimensional:
    def __init__(self, data):
        self.data = data
    def __getitem__(self, indices):
        if not isinstance(indices, tuple):
            indices = (indices,)
        return self._recursive_getitem(self.data, indices)
    def _recursive_getitem(self, data, indices):
        if not indices:
            return data
        head, *tail = indices
        # Handle Slicing
        if isinstance(head, slice):
            return [self._recursive_getitem(item, tuple(tail)) for item in data[head]]
        
        # Handle list of keys/indices (parallel indexing)
        elif isinstance(head, list):
            results = []
            for h in head:
                # Tuple Deep Indexing Path
                if isinstance(h, tuple):
                    try:
                        results.append(self._recursive_getitem(data, h + tuple(tail)))
                    except Exception:
                        results.append(None)
                        
                # Indexer Deep Indexing Path
                if isinstance(h, IndexPath):
                    try:
                        sub_result = self._recursive_getitem(data, h.path)
                        results.append(self._recursive_getitem(sub_result, tuple(tail)))
                    except Exception:
                        results.append(None)
                # Regular Parallel Indexing Path
                else:
                    try:
                        if isinstance(data, dict) and h in data:
                            results.append(self._recursive_getitem(data[h], tuple(tail)))
                        elif isinstance(data, list) and isinstance(h, int) and h < len(data):
                            results.append(self._recursive_getitem(data[h], tuple(tail)))
                        else:
                            results.append(None)
                    except Exception:
                        results.append(None)
            return results
        
        elif isinstance(head, IndexPath):
            try:
                sub_result = self._recursive_getitem(data, head.path)
                return self._recursive_getitem(sub_result, tuple(tail))
            except Exception:
                return None
        # Handle single index
        else:
            try:
                if isinstance(data, dict):
                    return self._recursive_getitem(data.get(head, None), tuple(tail))
                elif isinstance(data, list):
                    return self._recursive_getitem(data[head], tuple(tail))
                else:
                    return None
            except Exception:
                return None
    def _evaluate_index(self, data, head, tail):
        try:
            if isinstance(head, IndexPath):
                # Evaluate the path 1st
                sub_data = self._recursive_getitem(data, head.path)
                if head.condition:
                    if isinstance(sub_data, list):
                        if not any(head.condition(item) for item in sub_data):
                            return []  # Instead of None
                    elif not head.condition(sub_data):
                        return None
                return self._recursive_getitem(data, tuple(tail))
            elif isinstance(data, dict):
                return self._recursive_getitem(data.get(head, None), tuple(tail))
            elif isinstance(data, list):
                return self._recursive_getitem(data[head], tuple(tail))
            else:
                return None
        except Exception:
            return None
