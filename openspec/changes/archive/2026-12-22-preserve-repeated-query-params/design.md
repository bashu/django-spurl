# Design

## Context

See proposal.md for the motivation. The four handlers read parameters through `QueryString.dict`, which keeps one value per name. `QueryString.list` returns all pairs in order, with `None` for a parameter without a value.

The candidates below were run against `urlobject` 2.4.0 (the minimum version) and 3.0.0 (the installed one) with the same results.

## Goals / Non-Goals

**Goals:**

- Keep all pairs of a string or URL, in order.
- Leave the dictionary path as it is, including the `{**params}` copy that protects `QueryDict` values.

**Non-Goals:**

- Accepting a list of pairs from a template variable. It raises `TypeError` today and still does.

## Decisions

### Adding: pass the list of pairs

`add_query_params()` accepts a list of pairs and appends them one by one, so `.list` in place of `.dict` is enough.

`QueryString.multi_dict` looks like the obvious choice, but was rejected: it raises `TypeError` for `?flag`, which works today and can come from a visitor, and it groups values by name, turning `a=1&b=2&a=3` into `a=1&a=3&b=2`.

### Replacing: remove the names, then add the pairs

`set_query_params()` with a list does not work: each pair removes the previous one with the same name, so the last value still wins. Instead, remove all names that occur in the new query with `del_params()`, then append the pairs with `add_params()`.

Both `set_query` and `set_query_from` need these steps, so they live in one helper method of `SpurlURLBuilder`. Its name must not start with `handle_`, because such methods are treated as tag arguments.

### Skip empty input when replacing

Removing parameters re-encodes the rest of the query, for example `a=1;b=x/y` becomes `a=1&b=x%2Fy`. Today an empty `set_query` changes nothing. The helper keeps that: `del_params()` with no names must not run.

## Risks / Trade-offs

- [Templates that relied on the last value winning produce longer URLs] → Marked as breaking in the changelog, with the fix.
- [A page that passes its own URL through `add_query_from` onto a base with the same parameters repeats them on every click] → This already happens for single values. The README points to `set_query_from` for this case.
