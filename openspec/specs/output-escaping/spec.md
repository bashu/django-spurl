# output-escaping Specification

## Purpose

Defines when the `{% spurl %}` tag escapes the generated URL for HTML, so that escaping can be turned off only by an explicit choice and never by mistake.

## Requirements

### Requirement: Escaping follows the template by default

Without an `autoescape` argument, the tag SHALL escape the generated URL if and only if autoescaping is on in the surrounding template.

#### Scenario: Autoescaping is on in the template

- **WHEN** autoescaping is on and a template renders `{% spurl base="/x?a=1&b=2" %}`
- **THEN** the result is `/x?a=1&amp;b=2`

#### Scenario: Autoescaping is off in the template

- **WHEN** autoescaping is off and a template renders `{% spurl base="/x?a=1&b=2" %}`
- **THEN** the result is `/x?a=1&b=2`

### Requirement: A valid autoescape value overrides the template

The `autoescape` argument SHALL accept booleans and the strings `true`, `on`, `false` and `off` in any case, and the chosen value SHALL take precedence over the setting of the surrounding template.

#### Scenario: Escaping is turned off explicitly

- **WHEN** autoescaping is on in the template and `autoescape` is `False`, `"False"` or `"OFF"` for the base `/x?a=1&b=2`
- **THEN** the result is `/x?a=1&b=2`

#### Scenario: Escaping is turned on explicitly

- **WHEN** autoescaping is off in the template and `autoescape` is `True`, `"true"` or `"On"` for the base `/x?a=1&b=2`
- **THEN** the result is `/x?a=1&amp;b=2`

### Requirement: An invalid autoescape value is rejected

The tag SHALL raise `ValueError` when `autoescape` has any other value, SHALL name the argument and the accepted values in the error message, and SHALL NOT output the URL.

#### Scenario: Variable is missing

- **WHEN** a template renders `{% spurl base="/x" autoescape=missing %}` and the context has no variable `missing`
- **THEN** rendering raises `ValueError` with a message that names `autoescape` and the accepted values

#### Scenario: Value is not recognised

- **WHEN** `autoescape` is `"yes"`, `"1"`, the number `1` or `None`
- **THEN** rendering raises `ValueError` with a message that names `autoescape` and the accepted values
