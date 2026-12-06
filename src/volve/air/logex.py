"""Logex (Logical Expressions).

Logex is the base class for a tree structure of nodes similar to an AST:
Logex - Base class for Logex objects
And   - Composite predicate for binary AND expression (internal/branch node)
Or    - Composite predicate for binary OR  expression (internal/branch node)
Not   - Atomic    predicate for unary  NOT expression (internal/branch node)
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class Logex(ABC):
    """Logex base class"""
    __hash__ = object.__hash__

    @abstractmethod
    def __call__(self, value: object) -> bool:
        pass

    @abstractmethod
    def copy(self) -> Logex:
        pass

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Logex):
            return NotImplemented
        return self(other)

    def __ne__(self, other: object) -> bool:
        if isinstance(other, Logex):
            return NotImplemented
        return not self(other)

    def __and__(self, other: Logex) -> Logex:
        return And(self, other)

    def __or__(self, other: Logex) -> Logex:
        return Or(self, other)

    def __invert__(self) -> Logex:
        return Not(self)


class And(Logex):
    """Binary AND pairing of Logex objects."""
    def __init__(self, left: Logex, right: Logex) -> None:
        self._left, self._right = left, right

    def __call__(self, value: object) -> bool:
        return self._left(value) and self._right(value)

    def __repr__(self) -> str:
        return f"{self._left} & {self._right}"

    def copy(self) -> Logex:
        return And(self._left, self._right)


class Or(Logex):
    """Binary OR pairing of Logex objects."""
    def __init__(self, left, right) -> None:
        self._left, self._right = left, right

    def __call__(self, value: object) -> bool:
        return self._left(value) or self._right(value)

    def __repr__(self) -> str:
        return f"{self._left} | {self._right}"

    def copy(self) -> Logex:
        return Or(self._left, self._right)


class Not(Logex):
    """Unary NOT Logex object wrapper."""
    def __init__(self, inner) -> None:
        self._inner = inner

    def __call__(self, value: object) -> bool:
        return not self._inner(value)

    def __repr__(self) -> str:
        return f"~{self._inner}"

    def copy(self) -> Logex:
        return Not(self._inner)

