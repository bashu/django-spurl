# Proposal

## Why

The `autoescape` argument treats every value it does not recognise as "off". A missing variable, a typo or `1` silently disables HTML escaping, and if the URL contains user input, the page is open to cross-site scripting (XSS). Version 0.7.0 is unreleased and already makes `secure` strict, so this is the right moment to do the same for `autoescape`.

## What Changes

- **BREAKING**: `autoescape` accepts only booleans and the strings `true`, `on`, `false` and `off` in any case. Any other value, including a missing variable, raises `ValueError`.
- The README and the changelog describe the new rule.

Templates that pass a valid value, or do not use `autoescape`, render as before. Templates that relied on another value to turn escaping off must pass `False` or `"False"`.

Version 0.6.11 warned about invalid `secure` values but not about `autoescape`, so users get no advance warning. The changelog entry must therefore be explicit.

Out of scope: checking URL schemes such as `javascript:`, which escaping does not prevent.

## Capabilities

### New Capabilities

- `output-escaping`: when `{% spurl %}` escapes the generated URL for HTML and how a template controls it.

### Modified Capabilities

None. `query-parameters` is not affected.

## Impact

- Code: `handle_autoescape` and the check inside `handle_secure` in `src/spurl/templatetags/spurl.py`. The behaviour of `secure` does not change.
- Tests: `tests/test_templatetags.py`.
- Documentation: the `autoescape` section of `README.rst` and the 0.7.0 section of `CHANGES.rst`.
- Dependencies: none.
