# Design

## Context

See proposal.md for the motivation. `handle_autoescape` stores the result of `convert_to_boolean()`, which returns `False` for unknown strings and `None` for other types; `build()` treats both as "do not escape". Django resolves a missing variable to an empty string, so it takes the same path.

`handle_secure` already rejects such values with `ValueError`, but its check is written inside the handler.

## Goals / Non-Goals

**Goals:**

- One validation rule for both boolean arguments, with the same error text apart from the argument name.

**Non-Goals:**

- Changing the behaviour or error text of `secure`.
- Changing what `convert_to_boolean()` returns: it is importable and has its own test.

## Decisions

### Raise `ValueError` instead of falling back

Falling back to the template's own setting would also be safe, but would hide the mistake: the page would look right while the argument did nothing. An error shows the problem at the first render and matches `secure`.

### Move the check into a shared function

A module-level function next to `convert_to_boolean()` takes the argument name and the value, raises `ValueError` for anything unsupported and otherwise returns a boolean. Both handlers call it.

Alternatives considered:

- Copying the check into `handle_autoescape`: two copies of a security rule can drift apart.
- Making `convert_to_boolean()` itself strict: changes an importable function, and it does not know the argument name for the message.

### Validate while rendering

Variables have no value at compile time, so the check runs during rendering, as for `secure`. Checking literals earlier would create two error types for one mistake.

## Risks / Trade-offs

- [Pages that passed an invalid value start to fail after the upgrade] → Marked as breaking in the changelog, with the fix: pass `False` or `"False"` to turn escaping off.
- [Extracting the check could alter `secure`] → Existing `secure` tests cover valid and invalid values and must pass unchanged.
