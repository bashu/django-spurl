# Proposal

## Why

`{% spurl %}` treats empty values inconsistently. An unfilled model field, which is `None`, puts the word `None` into the URL in some arguments (`href="None"`) and breaks the page with `TypeError` or `AttributeError` in others. An empty `scheme` silently turns an `https` URL into `http`, and an empty `host` can produce a broken URL such as `http://:80/`.

## What Changes

- **BREAKING**: `None` means the same as an empty string in every argument except `secure` and `autoescape`, which keep raising `ValueError`. Before, `base`, `query`, `path_from` and `add_path_from` put the word `None` into the URL.
- **BREAKING**: an empty `scheme`, `host` or `port` leaves that part of the URL as it is. The same applies to `scheme_from` and `host_from` when the other URL has no scheme or host.
- The README and the changelog describe the rule.

Other arguments keep their current meaning of an empty value: for example, an empty `query`, `path` or `fragment` clears that part, and an empty `add_query` adds nothing.

Out of scope:

- `None` inside a string argument, as in `"a={{ value }}"`: Django itself renders it as `None`, and the `default_if_none` filter covers it.
- `None` as a value inside a dictionary: it already means a parameter without a value.
- `port_from` with a URL without a port: it removes the port, which means "use the default port, like the other URL".

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `tag-arguments`: adds requirements for `None` and for empty scheme, host and port. The existing requirement does not change.

## Impact

- Code: `apply_argument` and the handlers of `scheme`, `scheme_from`, `host`, `host_from` and `port` in `src/spurl/templatetags/spurl.py`.
- Tests: `tests/test_templatetags.py`.
- Documentation: the "Available arguments" section of `README.rst` and the 0.7.0 section of `CHANGES.rst`.
- Dependencies: none.
