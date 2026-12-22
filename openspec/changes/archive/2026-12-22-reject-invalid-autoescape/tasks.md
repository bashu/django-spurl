# Tasks

## 1. Reject invalid autoescape values

- [x] 1.1 Add a parametrized test to `tests/test_templatetags.py` for invalid `autoescape` values (missing variable, `"yes"`, `"1"`, `1`, `None`) that checks `ValueError` and the message; verify that every case fails before the fix
- [x] 1.2 Add a parametrized test for valid `autoescape` values that overrides the template setting in both directions, reusing existing tests where they already cover a scenario; verify that it passes before the fix
- [x] 1.3 Move the check from `handle_secure` into a shared function and use it in `handle_secure` and `handle_autoescape`, as described in `design.md`; verify that the tests from 1.1 and 1.2 and the unchanged `secure` tests pass
- [x] 1.4 Update the `autoescape` section of `README.rst`; verify that it lists the accepted values and says that any other value, including a missing variable, raises `ValueError`
- [x] 1.5 Add a breaking change entry under 0.7.0 in `CHANGES.rst`; verify that it explains the XSS risk and how to turn escaping off explicitly

## 2. Integration check

- [x] 2.1 Run the full test suite with `just test`; verify that all tests pass
