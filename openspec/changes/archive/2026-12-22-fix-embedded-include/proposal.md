# Proposal

## Why

Two small errors in `{% spurl %}` surface as confusing internal exceptions:

- `{\% include "..." %\}` inside an argument fails with `AttributeError: 'NoneType' object has no attribute 'template_name'`, although other embedded tags work.
- `{% spurl argument="x" %}` passes the check for unknown arguments and fails with `TypeError` only when the page is rendered. Version 0.7.0 promises `TemplateSyntaxError` when the template is loaded.

## What Changes

- An embedded `include` works, including paths relative to the template that contains the tag.
- `argument` is rejected like any other unknown argument.
- The changelog describes both fixes.

There are no breaking changes: both cases always fail today.

Out of scope: compiling string arguments once instead of on every render.

## Capabilities

### New Capabilities

- `embedded-templates`: how template code inside string arguments of `{% spurl %}` is rendered.
- `tag-arguments`: which arguments `{% spurl %}` accepts and when it reports unknown ones.

### Modified Capabilities

None.

## Impact

- Code: `SpurlURLBuilder` and `SpurlNode` in `src/spurl/templatetags/spurl.py`.
- Tests: `tests/test_templatetags.py`.
- Documentation: the 0.7.0 section of `CHANGES.rst`. The README needs no change.
- Dependencies: none.
