# Design

## Context

See proposal.md for the motivation. Five handlers in `SpurlURLBuilder` unpack a dictionary into keyword arguments, for example `add_query_params(**params)`. The `urlobject` methods are declared as `(self, *args, **kwargs)`, so a `self` key collides with the bound instance, and Python rejects keys that are not strings.

The same methods also accept a dictionary as their only positional argument. This was checked in the source of `urlobject` 2.4.0 (the minimum version) and 3.0.0 (the installed one); the relevant code is the same.

## Goals / Non-Goals

**Goals:**

- Parameter names never become Python argument names.
- Output stays identical for all input that works today.

**Non-Goals:**

- Changing how strings are parsed into parameters.
- Validating or converting values that are not dictionaries.

## Decisions

### Pass a plain copy of the dictionary: `method({**params})`

The obvious fix, `method(params)`, would silently lose data. For a positional argument `urlobject` calls `.items()`, and `QueryDict.items()` returns only the last value of each parameter. Unpacking with `**` reads the lists stored inside `QueryDict`, so all values survive. Observed with `a=1&a=2&b=3` added to `/x?a=0`:

| Call | Result |
|---|---|
| `add_query_params(**params)` (today) | `/x?a=0&a=1&a=2&b=3` |
| `add_query_params(params)` | `/x?a=0&a=2&b=3` |
| `add_query_params({**params})` | `/x?a=0&a=1&a=2&b=3` |

`{**params}` uses the same unpacking as today but allows any key. It also still raises `TypeError` for lists and `None`, so that behaviour does not change by accident.

Alternatives considered:

- `dict(params)`: works for `QueryDict`, but also accepts a list of pairs, which would quietly widen the public interface.
- `params.lists()`: exists only on Django's multi-value dictionaries, so it needs a type check.
- Renaming or skipping the `self` parameter: loses user data.

### Copy only where the caller supplies the dictionary

`add_query_from` and `set_query_from` build a plain `dict` from the URL themselves, so they pass it directly. The copy is needed only in `query`, `add_query` and `set_query`. A short comment in the code explains why, because the copy looks redundant.

## Risks / Trade-offs

- [Someone later removes the "redundant" copy] → A `QueryDict` test fails, and the comment explains the reason.
- [Unpacking a `QueryDict` into lists relies on how CPython treats `dict` subclasses] → The code already relies on it today; the new test makes the dependency visible.
- [Keys such as `None` still raise `TypeError`, now from `urlobject`] → Accepted: they have no meaningful parameter name.
