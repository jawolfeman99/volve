import random

import pytest

from volve import Nom
from volve.air.agex import Agex, o
from volve.air.oh import Ohs

_ = Nom()
T, F = True, False


def test_oh_matches_non_none():
    assert o == 1
    assert o == []
    assert not (o == None)  # noqa: E711
    assert o != None  # noqa: E711 - Oh.__ne__ is the inverse of __eq__
    assert not (o != 0)


def test_oh_is_hashable_and_unpacks():
    assert {o: 1}[o] == 1
    assert [*o] and isinstance([*o][0], Ohs)
    assert repr(o) == "o" and repr([*o][0]) == "*o"


def test_oh_getitem_builds_agex():
    pattern = o[1, o, 3]
    assert isinstance(pattern, Agex)
    assert pattern == [1, 2, 3]
    assert isinstance(o[5], Agex)


def test_elementwise_without_wildcards():
    assert (Agex([1, o, 3]) == [1, 2, 3]) == [T, T, T]
    assert (Agex([1, o, 3]) == [1, None, 4]) == [T, F, F]
    assert (Agex([_ > 0, _ < 0]) == [1, 1]) == [T, F]


def test_ne_negates_elementwise():
    assert (Agex([1, 2]) != [1, 3]) == [F, T]


def test_shape_mismatch_is_false_not_error():
    assert (Agex([1, 2]) == [1, 2, 3]) is False
    assert (Agex([1, *o, 2, 3]) == [1, 2]) is False
    assert (Agex([1, *o]) == 5) is False
    assert [1, 2, 3] not in [Agex([1, 2])]


@pytest.mark.parametrize(
    "pattern, data, expected",
    [
        ([1, *o, 4, *o, 7], [1, 2, 3, 4, 5, 6, 7], [T] * 7),
        # Best placement puts [-10, 7] over [6, 7]: only -10 fails
        ([1, *o, -10, 7, *o], [1, 2, 3, 4, 5, 6, 7], [T, T, T, T, T, F, T]),
        ([0, *o, 4], [1, 2, 3, 4], [F, T, T, T]),
        # A greedy left-to-right matcher gets this one wrong
        ([*o, 2, *o, 3, 9, *o], [2, 5, 2, 3, 9], [T] * 5),
        ([*o, 4, *o], [1, None, 4, None], [T, F, T, F]),
        ([o, o, o, o], [1, 2, 3, 4], [T] * 4),
        ([*o], [], []),
        ([*o], [1, None], [T, F]),
        ([_ > 0, *o], [1, -2, 3], [T, T, T]),
    ],
)
def test_wildcards(pattern, data, expected):
    assert (Agex(pattern) == data) == expected


def test_agex_equals_agex():
    assert Agex([1, 2]) == Agex([1, 2])
    assert not (Agex([1, 2]) == Agex([2, 1]))


@pytest.mark.parametrize("seed", range(25))
def test_spliced_wildcards_always_match_fully(seed):
    # Property: replacing random runs of non-None data with *o must still match everywhere
    rng = random.Random(seed)
    data = [rng.randint(0, 9) for _ in range(rng.randint(0, 12))]
    pattern, i = [], 0
    while i < len(data):
        if rng.random() < 0.3:
            run = rng.randint(0, 3)
            pattern.append(Ohs())
            i += run
        else:
            pattern.append(data[i])
            i += 1
    if not pattern or rng.random() < 0.5:
        pattern.append(Ohs())
    result = Agex(pattern) == data
    assert result == [True] * len(data)
