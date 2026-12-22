# Design

## Context

Every argument value is resolved in `SpurlURLBuilder.apply_argument` and passed to its handler. Django resolves a missing variable to an empty string, so most handlers already cope with that, but `None` reaches them unchanged.

An empty scheme is removed from the URL, and `set_sensible_defaults` then adds `http`. This is how `https` is downgraded.

The approach was tried on a copy of the package with Django 6.1.3: all 24 arguments gave the results in the specs, and the existing test suite passed.

## Goals / Non-Goals

**Goals:**

- One rule for `None` in one place.
- An empty value never downgrades the scheme or leaves a URL without a host.

**Non-Goals:**

- Changing how an empty value works in the query, path and fragment arguments.

## Decisions

### Convert `None` once, in `apply_argument`

`None` becomes an empty string right after the value is resolved, so handlers need no checks of their own and new arguments follow the rule automatically. Raising `ValueError` instead was rejected: `None` is ordinary data, while a missing variable, which is more likely a mistake, is already accepted.

The boolean arguments need no exception: an empty string is invalid there and raises `ValueError` too.

### Keep the current scheme, host and port when the new value is empty

These handlers return without a change when there is nothing to set. A URL with a scheme but no host is useless, so clearing them has no sensible meaning. Raising an error was rejected, since an optional value would then need an `{% if %}` around the tag.

`port` is compared with an empty string and not tested for truth, so that `0` is still treated as a port number.

## Risks / Trade-offs

- [A missing `host` goes unnoticed, because the URL keeps the old host] → It was unnoticed before as well, but gave a broken URL. The README states the rule.
- [Someone used `scheme=""` to turn `https` into `http`] → Listed as breaking in the changelog; `scheme="http"` or `secure="False"` does this explicitly.
- [The error for `secure=None` shows `''` instead of `None`] → Accepted: the message still names the argument and the accepted values.
