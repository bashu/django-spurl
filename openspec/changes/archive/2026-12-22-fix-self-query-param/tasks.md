# Tasks

## 1. Accept any parameter name

- [x] 1.1 Add parametrized tests to `tests/test_templatetags.py` for the `self` and integer key scenarios in `specs/query-parameters/spec.md`; verify that they fail with `TypeError` before the fix
- [x] 1.2 Add a parametrized `QueryDict` test for `query`, `add_query` and `set_query` that covers repeated parameters; verify that it passes before the fix, since it protects current behaviour
- [x] 1.3 Replace keyword unpacking in `handle_query`, `handle_add_query`, `handle_add_query_from`, `handle_set_query` and `handle_set_query_from` as described in `design.md`, with a comment about the copy; verify that the tests from 1.1 and 1.2 pass
- [x] 1.4 Add an entry under 0.7.0 in `CHANGES.rst`; verify that it names the affected arguments and the `TypeError`

## 2. Integration check

- [x] 2.1 Run the full test suite with `just test`; verify that all tests pass
