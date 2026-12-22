# query-parameters Specification

## Purpose

Defines how the `{% spurl %}` tag adds and replaces query parameters given as strings, dictionaries or other URLs, so that parameter names from user input cannot break rendering.

## Requirements

### Requirement: Any parameter name is accepted

The tag SHALL accept a query parameter with any text name in `query`, `add_query`, `add_query_from`, `set_query` and `set_query_from`, and SHALL NOT raise an error because of the name.

#### Scenario: Parameter named self comes from another URL

- **WHEN** a template renders `{% spurl base="/x?a=0" add_query_from=url %}` or the same tag with `set_query_from`, and `url` is `/y?self=1`
- **THEN** the result is `/x?a=0&self=1`

#### Scenario: Parameter named self comes from a string

- **WHEN** a template renders `{% spurl base="/x?a=0" add_query="self=1" %}` or the same tag with `set_query`
- **THEN** the result is `/x?a=0&self=1`

#### Scenario: Parameter named self comes from a dictionary

- **WHEN** `{"self": "1"}` is passed to `add_query` or `set_query` with the base `/x?a=0`
- **THEN** the result is `/x?a=0&self=1`

#### Scenario: Dictionary with self replaces the whole query

- **WHEN** `{"self": "1"}` is passed to `query` with the base `/x?a=0`
- **THEN** the result is `/x?self=1`

### Requirement: Integer dictionary keys are accepted

The tag SHALL accept dictionaries with integer keys in `query`, `add_query` and `set_query`, and SHALL use the decimal form of the key as the parameter name.

#### Scenario: Integer key is added

- **WHEN** `{1: "x"}` is passed to `add_query` or `set_query` with the base `/x?a=0`
- **THEN** the result is `/x?a=0&1=x`

#### Scenario: Integer key replaces the whole query

- **WHEN** `{1: "x"}` is passed to `query` with the base `/x?a=0`
- **THEN** the result is `/x?1=x`

### Requirement: Repeated parameters in request data are preserved

The tag SHALL keep every value of a repeated parameter when Django request data, such as `request.GET`, is passed to `query`, `add_query` or `set_query`.

#### Scenario: Repeated parameters are added

- **WHEN** request data parsed from `a=1&a=2&b=3` is passed to `add_query` with the base `/x?a=0`
- **THEN** the result is `/x?a=0&a=1&a=2&b=3`

#### Scenario: Repeated parameters replace existing ones

- **WHEN** request data parsed from `a=1&a=2&b=3` is passed to `query` or `set_query` with the base `/x?a=0`
- **THEN** the result is `/x?a=1&a=2&b=3`
