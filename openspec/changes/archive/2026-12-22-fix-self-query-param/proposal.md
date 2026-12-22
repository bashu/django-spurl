# Proposal

## Why

A query parameter named `self` makes `{% spurl %}` raise `TypeError`. When a template passes the request URL or its parameters to the tag, any visitor can trigger a 500 response for their own request by adding `?self=1` to the address.

## What Changes

- `query`, `add_query`, `add_query_from`, `set_query` and `set_query_from` accept a parameter with any name, including `self`.
- Dictionaries with integer keys, such as `{1: "x"}`, work in `query`, `add_query` and `set_query`. They raise `TypeError` today for the same reason.
- Repeated parameters keep working as they do now, including those in `request.GET`.

There are no breaking changes: only input that raises an error today behaves differently.

Out of scope, each needing its own change:

- `autoescape` with a missing variable turns escaping off.
- `add_query="a=2&a=3"` keeps only the last value.
- `None` or a list passed instead of a dictionary raises an error or gives an odd URL.

## Capabilities

### New Capabilities

- `query-parameters`: how `{% spurl %}` adds and replaces query parameters taken from strings, dictionaries and other URLs.

### Modified Capabilities

None. The project has no specs yet.

## Impact

- Code: five handlers in `src/spurl/templatetags/spurl.py`.
- Tests: `tests/test_templatetags.py`.
- Documentation: an entry under 0.7.0 in `CHANGES.rst`. The README needs no change.
- Dependencies: none. The minimum `urlobject` version stays at 2.4.0.
