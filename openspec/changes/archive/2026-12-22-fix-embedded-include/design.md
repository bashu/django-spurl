# Design

## Context

Spurl compiles string arguments with its own copy of Django's `compile_string`. The copy creates a `Parser` without an origin, but `include` reads `parser.origin.template_name` to resolve relative paths. `compile_string` already has an `origin` parameter and never uses it.

The tag accepts an argument if `SpurlURLBuilder` has a method `handle_<name>`. The internal method `handle_argument` matches this pattern by accident.

Both fixes were tried on a copy of the package with Django 6.1.3; the existing test suite passes with them.

## Goals / Non-Goals

**Goals:**

- Embedded tags can rely on `parser.origin`, as in any other template.
- Error locations on Django's debug page do not get worse.

**Non-Goals:**

- Pointing the debug page at the exact place inside a string argument.

## Decisions

### Give embedded templates their own origin

The origin has the text of the argument as its name, and the `template_name` and `loader` of the surrounding template. Relative paths then resolve against the surrounding template. Django sets `origin` on every parsed node, so `SpurlNode` already has it and passes it to the builder.

Passing the surrounding origin unchanged was rejected. Django would treat positions inside the argument as positions in the template file: in a trial, an error on line 3 was reported on line 1. A separate name makes the two origins unequal, so Django shows no location, as today.

### Rename `handle_argument` to `apply_argument`

After that only real arguments match `handle_<name>`. A separate list of allowed names was rejected: it would have to be kept in step with the methods.

## Risks / Trade-offs

- [Code outside the project that calls `handle_argument`, or creates `SpurlURLBuilder` itself, breaks] → Both are undocumented and internal; accepted.
- [The template text becomes the origin name and may appear in error messages] → It is the template author's own text, not user input.
