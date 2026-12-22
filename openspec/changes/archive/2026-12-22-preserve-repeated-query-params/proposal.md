# Proposal

## Why

`add_query`, `set_query`, `add_query_from` and `set_query_from` silently drop repeated parameters taken from a string or a URL: `a=2&a=3` becomes `a=3`. A link built with `add_query_from=request.get_full_path` therefore loses all but one value of a multiple-choice filter, while the same data passed as `request.GET` or through `query_from` stays complete.

## What Changes

- **BREAKING**: `add_query` and `add_query_from` add every parameter of the string or URL, in its original order.
- **BREAKING**: `set_query` and `set_query_from` remove the existing parameters with the same names, then add every new parameter in its original order.
- The README and the changelog describe the behaviour.

Output changes only when the same name occurs more than once within one argument value. Templates that relied on the last value winning must pass that parameter once. The change belongs in 0.7.0, which is unreleased and already has breaking changes.

Out of scope:

- Dictionaries and request data: they already keep repeated values.
- `toggle_query`: it switches a parameter between two single values, so repeated names have no meaning there.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `query-parameters`: adds requirements for repeated parameters and parameter order in strings and URLs. Existing requirements do not change.

## Impact

- Code: `handle_add_query`, `handle_add_query_from`, `handle_set_query` and `handle_set_query_from` in `src/spurl/templatetags/spurl.py`.
- Tests: `tests/test_templatetags.py`.
- Documentation: the `add_query` and `set_query` sections of `README.rst` and the 0.7.0 section of `CHANGES.rst`.
- Dependencies: none. The minimum `urlobject` version stays at 2.4.0.
