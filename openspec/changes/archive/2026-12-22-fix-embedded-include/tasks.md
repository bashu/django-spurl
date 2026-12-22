# Tasks

## 1. Embedded include

- [x] 1.1 Add tests to `tests/test_templatetags.py` for the three scenarios in `specs/embedded-templates/spec.md`, with templates kept in memory; verify that they fail with `AttributeError` before the fix
- [x] 1.2 Give embedded templates their own origin as described in `design.md`; verify that the tests from 1.1 pass
- [x] 1.3 Add an entry under 0.7.0 in `CHANGES.rst`; verify that it names `include` and the `AttributeError`

## 2. Unknown argument check

- [x] 2.1 Extend the existing unknown argument test to cover `argument`; verify that the new case fails before the fix
- [x] 2.2 Rename `handle_argument` to `apply_argument`; verify that the test from 2.1 passes and no reference to the old name remains in `src` and `tests`
- [x] 2.3 Mention `argument` in `CHANGES.rst` under 0.7.0; verify that the entry says it now raises `TemplateSyntaxError`

## 3. Integration check

- [x] 3.1 Run the full test suite with `just test`; verify that all tests pass
- [x] 3.2 Render a template with an error inside a string argument with template debugging on; verify that no wrong line is reported
