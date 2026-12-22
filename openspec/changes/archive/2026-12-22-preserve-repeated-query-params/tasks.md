# Tasks

## 1. Keep repeated parameters

- [x] 1.1 Add parametrized tests to `tests/test_templatetags.py` for repeated parameters in `add_query`, `add_query_from`, `set_query` and `set_query_from`, following `specs/query-parameters/spec.md`; verify that they fail before the fix because values are missing
- [x] 1.2 Add parametrized tests for parameters without a value and for empty input in the same four arguments; verify that they pass before the fix, since they protect current behaviour
- [x] 1.3 Change the four handlers as described in `design.md`; verify that the tests from 1.1 and 1.2 and the existing `QueryDict` and `self` tests pass
- [x] 1.4 Update the `add_query` and `set_query` sections of `README.rst`; verify that they describe repeated parameters and recommend `set_query_from` over `add_query_from` when the base may already have the same parameters
- [x] 1.5 Add a breaking change entry under 0.7.0 in `CHANGES.rst`; verify that it names the four arguments, shows an example and tells how to keep a single value

## 2. Integration check

- [x] 2.1 Run the full test suite with `just test`; verify that all tests pass
