# embedded-templates Specification

## Purpose

Defines how template code embedded in string arguments of the `{% spurl %}` tag is rendered, so that embedded tags behave as they do in the surrounding template.

## Requirements

### Requirement: Other templates can be included in an argument

The tag SHALL render an embedded `include` with the variables of the surrounding template and use its output as part of the argument.

#### Scenario: Template is included by name

- **WHEN** the template `path.txt` contains `/items/{{ item }}`, the variable `item` is `5`, and a template renders `{% spurl base="{\% include 'path.txt' %\}" add_query="a=1" %}`
- **THEN** the result is `/items/5?a=1`

#### Scenario: Template is included by relative path

- **WHEN** the template `shop/page.html` contains `{% spurl base="{\% include './path.txt' %\}" %}`
- **THEN** the template `shop/path.txt` is included

#### Scenario: Included template does not exist

- **WHEN** an embedded `include` names a template that does not exist
- **THEN** rendering raises `TemplateDoesNotExist` with the name of that template
