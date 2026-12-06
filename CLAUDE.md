# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

`volve` is an early-stage (v0.0.1) Python query library (requires Python >=3.11; deps: numpy, pandas) that aims to unify query styles from SQL/Pandas, Datalog/Prolog, Cypher, JMESPath, Egison and APL through operator overloading. Most of the design lives in `docs/` and is ahead of the implementation. Expect placeholder code and exploratory work in progress.

## Build / run

- Packaging: `pyproject.toml` (src layout, no build backend declared). Build with `python -m build`. The built artifacts in `dist/` and `src/volve.egg-info/` are committed to the repo.
- Tests: pytest, configured in `pyproject.toml` (`testpaths = test`, `pythonpath = src`, so no install is needed). Set up once with `py -m venv .venv` then `.\.venv\Scripts\python.exe -m pip install pytest`. Run all with `.\.venv\Scripts\python.exe -m pytest`; one test with `...pytest test/test_agex.py::test_wildcards`. No linter or CI config yet.
- `test/wildcard.py` and `test/data/trees.py` are not pytest files (no `test_` prefix). `wildcard.py` uses a `volve(...)` name that doesn't exist, so it does not run as-is.
- Many files (`docs/*.py`, `src/volve/air/regex.py`, `src/volve/air/_keyword_bool.py`, `src/volve/earth/nest_scratch.py`) are notebook-style scratch files with `#%%` cells meant to be run interactively (VS Code / Jupyter cells). They are not importable modules. `nest_scratch.py` does `from trees import *`, which resolves to `test/data/trees.py` only when that directory is on the path. Keep scratch code out of modules that `__init__.py` imports, or `import volve` breaks.
- On this machine Python is reached through the `py` launcher (3.14); `python` is the Microsoft Store stub. Smoke test: run `py -c "import volve"` from `src/`. Python 3.14 defers annotation evaluation, so it won't catch forward-reference errors that 3.11–3.13 raise. Use `from __future__ import annotations` in modules with self-referencing type hints.

## Architecture: the "elements"

`docs/specs.py` sets out the organizing idea: four "elemental" query approaches, each meant to become a subpackage, all interoperating:
- **AIR**: logical/pattern matching (Prolog/Datalog/Egison) → `src/volve/air/`
- **EARTH**: tree/path indexing (JMESPath) → `src/volve/earth/`
- **FIRE**: graph (Cypher). Not started.
- **WATER**: relational (SQL/Pandas/Polars). Not started.

Other stated goals: every volve object behaves like an array (vectorized/parallel results), control flow expressed as data (dicts/JSON), and concision.

### AIR: "Gexes" (pattern-matching objects)
Key convention: **`==` means "pattern matches", not object equality** (use `is` for identity). Patterns are built by overloading comparison and bitwise operators on placeholder objects:
- `logex.py`: `Logex` ABC, a predicate tree. `__eq__`/`__ne__` against a non-Logex value evaluates the predicate. `&`, `|`, `^`, `~` build `And`/`Or`/`Xor`/`Not` nodes. Subclasses implement `__call__(value) -> bool` and `copy()`. `Logex.__bool__` deliberately raises `TypeError`: `and`/`or`/`not` and chained comparisons (`18 < _ < 65`) would otherwise silently drop a condition. Don't remove it.
- `pod.py`: `Pod(clo, desc)` is the leaf Logex wrapping a closure. A `TypeError` inside the closure (incomparable value) counts as no match.
- `nom.py`: `Nom` is the anonymous placeholder, used as `_ = Nom()`. All six comparisons return a `Pod`.
- `oh.py` / `agex.py`: `o` (defined in `agex.py`) matches any single non-`None` value; `*o` unpacks to an `Ohs` variable-length wildcard. `Agex(pattern) == items` returns a list of bools, one per item, or a plain `False` when the shapes can't fit. `_match_wild` is a DP that picks the placement with the most matches (leftmost on ties). `o[a, b]` builds an `Agex`.
- `regex.py`: several successive drafts of slash-delimited regex helpers (`find`, `search`, `_unslash_regex`, interpolation) plus Datalog experiments. Later definitions shadow earlier ones.

### EARTH
`nest.py`: `Indexer` / `IndexPath`. `_['a', 0, :, 'b']` builds a path tuple, and comparisons (or `.contains(x)`, since `in` can't be overloaded) attach a condition. Like `Logex`, `IndexPath.__bool__` raises. `MultiDimensional` resolves index tuples (the module docstring has examples):
- A plain key or index is strict: a missing one raises.
- `{key}` is optional: missing gives `None`.
- A list of keys is lenient parallel picks: missing ones give `None`.
- A slice fans out (over values on a dict).
- A conditioned `IndexPath` filters list elements, or keeps or drops a single value. Dropped values use the internal `_SKIP` sentinel.

`nest_scratch.py` predates these rules, so some of its cells may now raise.

### Public API
`src/volve/__init__.py` exports `Logex`, `Nom`, `Pod`, `Indexer`, `IndexPath`. Keep the imports and `__all__` in sync when adding exports. `src/volve/volve.py` holds an empty placeholder `volve` class.

## Docs
`docs/specs.py` (spec and glossary: Plock, Nom, Gex, Logex, Agex, etc.), `docs/air_doc.py` (Gex semantics), `docs/history.py`, and `docs/ideas.py` (a large ideation dump) are prose and pseudo-code saved as `.py` files. They are not executable. Read the glossary in `specs.py` before naming new concepts.
