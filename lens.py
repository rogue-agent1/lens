#!/usr/bin/env python3
"""lens - Functional lenses for immutable data access and update."""
import sys, copy

class Lens:
    def __init__(self, getter, setter):
        self._get = getter
        self._set = setter
    
    def get(self, obj):
        return self._get(obj)
    
    def set(self, obj, value):
        return self._set(obj, value)
    
    def modify(self, obj, fn):
        return self.set(obj, fn(self.get(obj)))
    
    def compose(self, other):
        """Compose two lenses (this focuses first, then other)."""
        return Lens(
            getter=lambda obj: other.get(self.get(obj)),
            setter=lambda obj, val: self.modify(obj, lambda inner: other.set(inner, val))
        )
    
    def __rshift__(self, other):
        return self.compose(other)

def prop(key):
    """Lens for dict property."""
    def getter(obj):
        return obj[key] if isinstance(obj, dict) else getattr(obj, key)
    def setter(obj, val):
        if isinstance(obj, dict):
            new = dict(obj)
            new[key] = val
            return new
        new = copy.copy(obj)
        setattr(new, key, val)
        return new
    return Lens(getter, setter)

def index(i):
    """Lens for list index."""
    def getter(obj): return obj[i]
    def setter(obj, val):
        new = list(obj)
        new[i] = val
        return new
    return Lens(getter, setter)

def path(*keys):
    """Compose lenses from path of keys."""
    lenses = [prop(k) if isinstance(k, str) else index(k) for k in keys]
    result = lenses[0]
    for l in lenses[1:]:
        result = result.compose(l)
    return result

def each():
    """Traversal over all elements."""
    def getter(obj): return list(obj)
    def setter(obj, val):
        if isinstance(val, list):
            return val
        return [val for _ in obj]
    return Lens(getter, setter)

def where(pred):
    """Lens that filters."""
    def getter(obj): return [x for x in obj if pred(x)]
    def setter(obj, val):
        result = []
        vi = iter(val) if isinstance(val, list) else iter([val] * len(obj))
        for x in obj:
            if pred(x):
                try: result.append(next(vi))
                except StopIteration: result.append(x)
            else:
                result.append(x)
        return result
    return Lens(getter, setter)

def test():
    data = {"name": "Alice", "address": {"city": "NYC", "zip": "10001"}}
    
    # Simple prop
    name_lens = prop("name")
    assert name_lens.get(data) == "Alice"
    updated = name_lens.set(data, "Bob")
    assert updated["name"] == "Bob"
    assert data["name"] == "Alice"  # Immutable!
    
    # Nested
    city_lens = prop("address") >> prop("city")
    assert city_lens.get(data) == "NYC"
    updated = city_lens.set(data, "LA")
    assert updated["address"]["city"] == "LA"
    assert data["address"]["city"] == "NYC"
    
    # Path shorthand
    zip_lens = path("address", "zip")
    assert zip_lens.get(data) == "10001"
    
    # Modify
    upper = name_lens.modify(data, str.upper)
    assert upper["name"] == "ALICE"
    
    # List index
    arr = [10, 20, 30]
    assert index(1).get(arr) == 20
    assert index(1).set(arr, 99) == [10, 99, 30]
    
    # Nested list
    matrix = {"grid": [[1,2],[3,4]]}
    cell = path("grid", 0, 1)
    assert cell.get(matrix) == 2
    updated = cell.set(matrix, 99)
    assert updated["grid"][0][1] == 99
    assert matrix["grid"][0][1] == 2
    
    print("All tests passed!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test()
    else:
        print("Usage: lens.py test")
