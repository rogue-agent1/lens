#!/usr/bin/env python3
"""lens - Functional lenses for immutable nested data access and update."""
import sys, copy

class Lens:
    def __init__(self, getter, setter):
        self._getter = getter
        self._setter = setter

    def get(self, obj):
        return self._getter(obj)

    def set(self, obj, value):
        return self._setter(obj, value)

    def modify(self, obj, fn):
        return self.set(obj, fn(self.get(obj)))

    def compose(self, other):
        def getter(obj):
            return other.get(self.get(obj))
        def setter(obj, value):
            inner = self.get(obj)
            new_inner = other.set(inner, value)
            return self.set(obj, new_inner)
        return Lens(getter, setter)

def key_lens(k):
    def getter(d):
        return d[k]
    def setter(d, v):
        new = dict(d)
        new[k] = v
        return new
    return Lens(getter, setter)

def idx_lens(i):
    def getter(lst):
        return lst[i]
    def setter(lst, v):
        new = list(lst)
        new[i] = v
        return new
    return Lens(getter, setter)

def attr_lens(name):
    def getter(obj):
        return getattr(obj, name)
    def setter(obj, v):
        new = copy.copy(obj)
        setattr(new, name, v)
        return new
    return Lens(getter, setter)

def path_lens(*keys):
    lens = key_lens(keys[0])
    for k in keys[1:]:
        lens = lens.compose(key_lens(k))
    return lens

def test():
    data = {"name": "Alice", "age": 30}
    name_l = key_lens("name")
    assert name_l.get(data) == "Alice"
    new_data = name_l.set(data, "Bob")
    assert new_data["name"] == "Bob"
    assert data["name"] == "Alice"
    upper = name_l.modify(data, str.upper)
    assert upper["name"] == "ALICE"
    nested = {"user": {"address": {"city": "SF"}}}
    city_l = path_lens("user", "address", "city")
    assert city_l.get(nested) == "SF"
    updated = city_l.set(nested, "NYC")
    assert updated["user"]["address"]["city"] == "NYC"
    assert nested["user"]["address"]["city"] == "SF"
    lst = [10, 20, 30]
    second = idx_lens(1)
    assert second.get(lst) == 20
    new_lst = second.set(lst, 99)
    assert new_lst == [10, 99, 30]
    assert lst == [10, 20, 30]
    users = {"users": [{"name": "A"}, {"name": "B"}]}
    first_user_name = key_lens("users").compose(idx_lens(0)).compose(key_lens("name"))
    assert first_user_name.get(users) == "A"
    updated = first_user_name.set(users, "Z")
    assert updated["users"][0]["name"] == "Z"
    print("All tests passed!")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("lens: Functional lenses. Use --test")
