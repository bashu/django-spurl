# tag-arguments Specification

## Purpose

Defines which arguments the `{% spurl %}` tag accepts, so that mistakes in argument names are found when a template is loaded and not when a page is shown.

## Requirements

### Requirement: Unknown arguments are rejected when the template is loaded

The tag SHALL raise `TemplateSyntaxError` that names the argument when a template with an undocumented argument name is loaded.

#### Scenario: Argument name is misspelled

- **WHEN** a template containing `{% spurl base="/x" add_qurey="a=1" %}` is loaded
- **THEN** loading raises `TemplateSyntaxError` that names `add_qurey`

#### Scenario: Argument name matches an internal name

- **WHEN** a template containing `{% spurl argument="x" %}` is loaded
- **THEN** loading raises `TemplateSyntaxError` that names `argument`

### Requirement: None means an empty value

The tag SHALL treat `None` passed to any argument other than `secure` and `autoescape` exactly like an empty string.

#### Scenario: None is passed as the base URL

- **WHEN** a template renders `{% spurl base=url %}` and `url` is `None`
- **THEN** the result is an empty string

#### Scenario: None is passed as a query

- **WHEN** `None` is passed to `query` with the base `/x?a=1`
- **THEN** the result is `/x`

#### Scenario: None is passed where nothing is to be added

- **WHEN** `None` is passed to `add_query`, `set_query`, `toggle_query` or `remove_query_param` with the base `/x?a=1`
- **THEN** the result is `/x?a=1`

#### Scenario: None is passed instead of another URL

- **WHEN** `None` is passed to `path_from` with the base `http://example.com/x`
- **THEN** the result is `http://example.com`

#### Scenario: None is passed to a boolean argument

- **WHEN** `None` is passed to `secure` or `autoescape`
- **THEN** rendering raises `ValueError`

### Requirement: Empty scheme, host and port leave the URL as it is

The tag SHALL NOT change the scheme, host or port of the URL when `scheme`, `host` or `port` is empty, or when the URL passed to `scheme_from` or `host_from` has no scheme or host.

#### Scenario: Value is empty

- **WHEN** an empty string, `None` or a missing variable is passed to `scheme`, `host` or `port` with the base `https://example.com:8000/x`
- **THEN** the result is `https://example.com:8000/x`

#### Scenario: Other URL has no scheme or host

- **WHEN** `/y` is passed to `scheme_from` or `host_from` with the base `https://example.com:8000/x`
- **THEN** the result is `https://example.com:8000/x`

#### Scenario: Port is not a number

- **WHEN** `abc` is passed to `port`
- **THEN** rendering raises `ValueError`
