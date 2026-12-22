# Tasks

## 1. Treat None as an empty value

- [x] 1.1 Add parametrized tests to `tests/test_templatetags.py` for the `None` scenarios in `specs/tag-arguments/spec.md`, using existing tests for `secure` and `autoescape` where they already cover a scenario; verify that the cases that are wrong today fail before the fix
- [x] 1.2 Convert `None` to an empty string in `apply_argument`; verify that the tests from 1.1 pass

## 2. Keep scheme, host and port

- [x] 2.1 Add parametrized tests for an empty string, `None` and a missing variable in `scheme`, `host` and `port`, for `/y` in `scheme_from` and `host_from`, and for a port that is not a number; verify that the first two groups fail before the fix
- [x] 2.2 Change the handlers of `scheme`, `scheme_from`, `host`, `host_from` and `port` as described in `design.md`; verify that the tests from 2.1 pass

## 3. Documentation

- [x] 3.1 Describe empty values in the "Available arguments" section of `README.rst`; verify that it covers `None`, missing variables, the scheme, host and port rule, and the `secure` and `autoescape` exception
- [x] 3.2 Add breaking change entries under 0.7.0 in `CHANGES.rst`; verify that they mention the word `None` in URLs and the change from `https` to `http`

## 4. Integration check

- [x] 4.1 Run the full test suite on Django 5.2, 6.0 and 6.1; verify that all tests pass
