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
