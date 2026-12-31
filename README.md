# Super URLs for Django

[![PyPI version](https://badge.fury.io/py/django-spurl.svg)](https://badge.fury.io/py/django-spurl)
[![Supported Python versions](https://img.shields.io/pypi/pyversions/django-spurl.svg)](https://pypi.python.org/pypi/django-spurl/)
[![Supported Django versions](https://img.shields.io/pypi/djversions/django-spurl.svg)](https://pypi.python.org/pypi/django-spurl/)
[![Tests](https://github.com/bashu/django-spurl/actions/workflows/test.yml/badge.svg)](https://github.com/bashu/django-spurl/actions/workflows/test.yml)

**Spurl** is a template tag for changing any part of a URL: query, path,
host, scheme or fragment. It works with external URLs too, not only with the
current page.

```html+django
{% load spurl %}

{# url = "https://example.com/?page=2" #}
{% spurl base=url add_query="ref=mysite" %}
{# https://example.com/?page=2&ref=mysite #}

{# url = "http://example.com/img/1.png" #}
{% spurl base=url host="cdn.example.com" scheme="https" %}
{# https://cdn.example.com/img/1.png #}

{# current page is /list/?page=2&sort=asc #}
{% spurl base=request.get_full_path toggle_query="sort=asc,desc" %}
{# /list/?page=2&sort=desc #}
```

In HTML `&` is escaped as `&amp;`, same as Django does.

### Do I need it if Django has `{% querystring %}`?

If you only need to change the query of the current page (pagination, filters),
use the built-in tag, it is enough:

```html+django
{% querystring page=3 %}
```

Spurl is for the other cases:

| | `{% querystring %}` | `{% spurl %}` |
|---|---|---|
| Set or remove query parameters | yes | yes |
| Change a URL from a variable or database | no | yes |
| Change host, path, scheme, port, fragment | no | yes |
| Toggle a value (`asc` / `desc`) | no | yes |
| Copy a part from another URL | no | yes |
| Extra dependency | no | yes |

Spurl is built on top of Zachary Voase's excellent
[urlobject](https://github.com/zacharyvoase/urlobject/).

Maintained by [Basil Shubin](https://github.com/bashu/) (who is available for
freelance/contract work), and some great
[contributors](https://github.com/bashu/django-spurl/contributors).

## Installation

Either checkout `spurl` from GitHub, or install using pip:

```shell
pip install django-spurl
```

Add `spurl` to your `INSTALLED_APPS`:

```python
INSTALLED_APPS = (
    ...
    'spurl',
)
```

Finally, whenever you want to use Spurl in a template, you need to load
its template library:

```html+django
{% load spurl %}
```

## Usage

Spurl is **not** a replacement for Django's built-in `{% url %}`
template tag. It is a general-purpose toolkit for manipulating URL
components in templates. You can use it alongside `{% url %}` if you
like (see below).

Spurl provides a single template tag, called (surprisingly enough),
`spurl`. You call it with a set of `key=value` keyword arguments,
which are described fully below.

To show some of the features of Spurl, we'll go over a couple of simple
example use cases.

### Adding query parameters to URLs

Say you have a list of external URLs in your database. When you create
links to these URLs in a template, you need to add a
`referrer=mysite.com` query parameter to each. The simple way to do
this might be:

```html+django
{% for url, title in list_of_links %}
    <a href="{{ url }}?referrer=mysite.com">{{ title }}</a>
{% endfor %}
```

The problem here is that you don't know in advance if the URLs stored in
your database *already* have query parameters. If they do, you'll
generate malformed links like
`http://www.example.com?foo=bar?referrer=mysite.com`.

Spurl can fix this. Because it knows about the components of a URL, it
can add parameters onto an existing query, if there is one.

```html+django
{% for url, title in list_of_links %}
    <a href="{% spurl base=url add_query="referrer=mysite.com" %}">{{ title }}</a>
{% endfor %}
```

Note that **when you pass a literal string to Spurl, you have to wrap it
in double quotes**. If you don't, Spurl will assume it's a variable name
and try to look it up in the template's context.

### SSL-sensitive external URLs.

Suppose your site needs to display a gallery of images, the URLs of
which have come from some third-party web API. Additionally, imagine
your site needs to run both in secure and non-secure mode - the same
content is available at both `https` or `http` URLs (depending on
whether a visitor is logged in, say). Some browsers will complain loudly
(displaying "Mixed content warnings" to the user) if the page being
displayed is `https` but some of the assets are `http`. Spurl can
fix this.

```html+django
{% for image_url in list_of_image_urls %}
    <img src="{% spurl base=image_url secure=request.is_secure %}" />
{% endfor %}
```

This will take the image URL you supply and replace the scheme component
(the `http` or `https` bit) with the correct version, depending on
the return value of `request.is_secure()`. Note that the above assumes
you're using a `RequestContext` so that `request` is available in
your template.

### Using alongside `{% url %}`

Notice that Spurl's functionality doesn't overlap with Django's built-in
`{% url %}` tag. Spurl doesn't know about your urlconf, and doesn't do
any URL reversing. In fact, Spurl is mostly useful for manipulating
**external** URLs, rather than URLs on your own site. However, you can
easily use Spurl with `{% url %}` if you need to. You just have to use
the `as` keyword to put your reversed URL in a template variable, and
then pass this to Spurl. As it's a relative path (rather than a full
URL) you should pass it using the `path` argument. For example, say
you want to append some query parameters to a URL on your site:

```html+django
{% url your_url_name as my_url %}
<a href="{% spurl path=my_url query="foo=bar&bar=baz" %}">Click here!</a>
```

There is another way to use Spurl with `{% url %}`, see *Embedding
template tags* below.

### Available arguments

Below is a full list of arguments that Spurl understands.

Arguments are applied from left to right, and each one works on the
result of the previous ones. So put `base` first, because it replaces
the whole URL, and `query` before `add_query`. If the URL has no host
yet, put `host` before `port` and `auth`:

```html+django
{% spurl host="example.com" port="8080" path="/some/path/" %}
```

This will return `http://example.com:8080/some/path/`

A missing variable and `None` both mean an empty value. An empty
`scheme`, `host` or `port` leaves that part of the URL as it is, and
an empty `add_query` or `set_query` changes nothing. An empty
`query`, `path` or `fragment` clears that part. Only `secure` and
`autoescape` don't accept empty values and raise `ValueError`.

#### base

If you pass a `base` argument to Spurl, it will parse its contents and
use this as the base URL upon which all other arguments will operate. If
you *don't* pass a `base` argument, Spurl will generate a URL from
scratch based on the components that you pass in separately.

#### scheme

Set the scheme component of the URL. Example:

```html+django
{% spurl base="http://example.com" scheme="ftp" %}
```

This will return `ftp://example.com`

> **Note**
>
> `scheme` (and `secure`, below) only makes sense for URLs that have
> a host. If the URL has no host, for example `base="/foo/bar"`, you
> will get `https:///foo/bar`, which browsers don't treat as a link to
> your site. Start from the current page's URL instead, for example
> `{% spurl base=request.build_absolute_uri path="/foo/bar" query="" scheme="https" %}`.

See also: `scheme_from`, below.

#### host

Set the host component of the URL. Example:

```html+django
{% spurl base="http://example.com/some/path/" host="google.com" %}
```

This will return `http://google.com/some/path/`

If the URL has a port, it is kept. To change it, use the separate
`port` argument: `host="google.com" port="8080"`.

See also: `host_from`, below.

#### auth

Handle HTTP Basic authentication, username and password can be passed in
URL. Example:

```html+django
{% spurl base="https://example.com" auth="user:pass" %}
```

This will return `https://user:pass@example.com`

#### path

Set the path component of the URL. Example:

```html+django
{% spurl base="http://example.com/some/path/" path="/different/" %}
```

This will return `http://example.com/different/`

See also: `path_from`, below.

#### add_path

Append a path component to the existing path. You can add multiple
`add_path` calls, and the results of each will be combined. Example:

```html+django
{% spurl base=STATIC_URL add_path="javascript" add_path="lib" add_path="jquery.js" %}
```

This will return `http://cdn.example.com/javascript/lib/jquery.js`
(assuming `STATIC_URL` is set to `http://cdn.example.com`)

Don't start the value with a slash: `add_path="/lib"` replaces the
existing path. Write special characters as they are, because Spurl
encodes them for you: `add_path="my file"` adds `my%20file`.

See also: `add_path_from`, below.

#### fragment

Set the fragment component of the URL. Example:

```html+django
{% spurl base="http://example.com" fragment="myfragment" %}
```

This will return `http://example.com/#myfragment`

See also: `fragment_from`, below.

#### port

Set the port component of the URL. Example:

```html+django
{% spurl base="http://example.com/some/path/" port="8080" %}
```

This will return `http://example.com:8080/some/path/`

See also: `port_from`, below.

#### query

Set the query component of the URL. Example:

```html+django
{% spurl base="http://example.com/" query="foo=bar&bar=baz" %}
```

This will return `http://example.com/?foo=bar&bar=baz`

The `query` argument can also be passed a dictionary from your
template's context.

```python
# views.py
def my_view(request):
    my_query_params = {"foo": "bar", "bar": "baz"}
    return render(
        request, "path/to/template.html", {"my_query_params": my_query_params}
    )
```

```html+django
<!-- template.html -->
{% spurl base="http://example.com/" query=my_query_params %}
```

This will return `http://example.com/?foo=bar&bar=baz`

Finally, you can pass individual template variables to the query. To do
this, Spurl uses Django's template system. For example:

```html+django
{% spurl base="http://example.com/" query="foo={{ variable_name }}" %}
```

See also: `query_from`, below.

#### add_query

Append a set of parameters to an existing query. If your base URL might
already have a query component, this will merge the existing parameters
with your new ones. Example:

```html+django
{% spurl base="http://example.com/?foo=bar" add_query="bar=baz" %}
```

This will return `http://example.com?foo=bar&bar=baz`

You can add multiple `add_query` calls, and the results of each will
be combined:

```html+django
{% spurl base="http://example.com/" add_query="foo=bar" add_query="bar=baz" %}
```

This will return `http://example.com?foo=bar&bar=baz`

Like the `query` argument above, the values passed to `add_query`
can also be dictionaries, and they can contain Django template
variables.

Repeated parameters are all added, in their original order:

```html+django
{% spurl base="http://example.com/?a=1" add_query="a=2&a=3" %}
```

This will return `http://example.com/?a=1&a=2&a=3`

If the base URL may already have the same parameters, use `set_query`
or `set_query_from` instead, so that they are replaced and not repeated.

See also: `add_query_from`, below.

#### set_query

Appends a set of parameters to an existing query, overwriting existing
parameters with the same name. Otherwise uses the exact same syntax as
`add_query`. Repeated parameters are kept here too:

```html+django
{% spurl base="http://example.com/?a=1" set_query="a=2&a=3" %}
```

This will return `http://example.com/?a=2&a=3`

See also: `set_query_from`, below.

#### toggle_query

Toggle the value of one or more query parameters between two possible
values. Useful when reordering list views. Example:

```html+django
{% spurl base=request.get_full_path toggle_query="sort=ascending,descending" %}
```

If the value of `request.get_full_path()` doesn't have a `sort`
parameter, one will be added with a value of `ascending` (the first
item in the list is the default). If it already has a `sort`
parameter, and it is currently set to `ascending`, it will be set to
`descending`. If it's already set to `descending`, it will be set to
`ascending`.

You can also specify the options as a dictionary, mapping the parameter
name to a two-tuple containing the values to toggle. Example:

```python
# views.py

SORT_PARAM = "sort"
ASCENDING = "ascending"
DESCENDING = "descending"


def my_view(request):

    if request.GET.get(SORT_PARAM, ASCENDING) == DESCENDING:
        object_list = MyModel.objects.order_by("-somefield")
    else:
        object_list = MyModel.objects.order_by("somefield")

    return render(
        request,
        "path/to/template.html",
        {
            "object_list": object_list,
            "sort_params": {SORT_PARAM: (ASCENDING, DESCENDING)},
        },
    )
```

```html+django
<!-- template.html -->
<a href="{% spurl base=request.get_full_path toggle_query=sort_params %}">Reverse order</a>
```

#### remove_query_param

Remove a query parameter from an existing query:

```html+django
{% spurl base="http://example.com/?foo=bar&bar=baz" remove_query_param="foo" %}
```

This will return `http://example.com?bar=baz`

Again, you can add multiple `remove_query_param` calls, and the
results will be combined:

```html+django
{% spurl base="http://example.com/?foo=bar&bar=baz" remove_query_param="foo" remove_query_param="bar" %}
```

This will return `http://example.com/`

You can also remove parameters with specific values:

```html+django
{% spurl base="http://example.com/?foo=bar&bar=baz&foo=baz" remove_query_param="foo" remove_query_param="foo=baz" %}
```

This will return `http://example.com/?bar=baz`

Finally, you can pass individual template variables to the
`remove_query_param` calls. To do this, Spurl uses Django's template
system. For example:

```html+django
{% spurl base="http://example.com/?foo=bar&bar=baz" remove_query_param="{{ variable_name }}" %}
```

#### secure

Control whether the generated URL starts with `http` or `https`. The
value of this argument can be a boolean (`True` or `False`), if
you're using a context variable. If you're using a literal argument
here, it must be a quoted string. The strings `"True"` or `"on"`
(case-insensitive) will be converted to `True`, and `"False"` or
`"off"` to `False`. Any other value, including a missing variable,
raises `ValueError`. Example:

```html+django
{% spurl base="http://example.com/" secure="True" %}
```

This will return `https://example.com/`

As with `scheme`, the URL must have a host for this to be useful.

#### autoescape

By default, Spurl will escape its output in the same way as Django's
template system. For example, an `&` character in a URL will be
rendered as `&amp;`. You can override this behaviour by passing an
`autoescape` argument, which must be either a boolean (if passed from
a template variable) or a string. The strings `"True"` or `"on"`
(case-insensitive) will be converted to `True`, and `"False"` or
`"off"` to `False`. Any other value, including a missing variable,
raises `ValueError`.

### Added bonus: `_from` parameters

As well as those listed above, Spurl provides a family of parameters for
*combining* URLs. Given a base URL to start with, you can copy a
component from another URL. These arguments expect to be passed a full
URL (or anything that can be understood by `URLObject.parse`). This
URL will be parsed, and then the component in question will be extracted
and combined with the base URL.

Below is a full list of the available `_from` methods. They have
identical semantics to their counterparts above (except they expect a
full URL, not just a URL component).

- `query_from`
- `add_query_from`
- `set_query_from`
- `scheme_from`
- `host_from`
- `path_from`
- `add_path_from`
- `fragment_from`
- `port_from`

Example:

```html+django
{% spurl base="http://example.com/foo/bar/?foo=bar" path_from="http://another.com/something/?bar=foo" %}
```

This will return `http://example.com/something/?foo=bar`

### Building a URL without displaying it

Like Django's `{% url %}` tag, Spurl allows you to insert the
generated URL into the template's context for later use. Example:

```html+django
{% spurl base="http://example.com" secure="True" as secure_url %}
<p>The secure version of the url is {{ secure_url }}</p>
```

The saved URL is already escaped for HTML. If you want to pass it to
another `{% spurl %}` tag, turn escaping off in the first one, or `&`
will be escaped twice:

```html+django
{% spurl base="/list/?a=1&b=2" autoescape="False" as list_url %}
<a href="{% spurl base=list_url add_query="c=3" %}">Next</a>
```

`{{ list_url }}` is still safe to use in the template: Django escapes
it like any other variable.

### Embedding template tags

As mentioned above, Spurl uses Django's template system to individually
parse most string arguments. This allows the use of syntax such as:

```html+django
{% spurl base="http://example.com" add_query="foo={{ bar }}" %}
```

Only plain string literals written in the template itself are rendered
this way. Values that come from template variables, or that pass through
a filter, are used as they are, so user input passed to Spurl is never
executed as a template.

The arguments `scheme`, `secure`, `port`, `autoescape` and all
`_from` arguments are never rendered this way. Pass them a variable
directly, without quotes: `scheme=my_scheme`.

This works fine for variable and filters, but what if we want to use
other template tags *inside* our Spurl tag? We can't nest `{%` and
`%}` tokens inside each other, because Django's template parser would
get very confused. Instead, we have to escape the inner set of tag
markers with backslashes:

```html+django
{% spurl base="http://example.com" add_query="next={\% url 'home' %\}" %}
```

Note that any tags or filters loaded in your template are automatically
available in the nested templates used to render each variable. This
means we can do:

```html+django
{% spurl base="{\% url 'home' %\}" %}
```

Be careful with your quotation marks! If you use double-quotes to
surround the nested template, you have to use single quotes inside it.

**Warning!** This functionality only exists to serve the most complex of
use cases, and is extremely magical (and probably a bad idea). You may
prefer to use:

```html+django
{% url "home" as my_url %}
{% spurl base=my_url %}
```

### Using values from your users

Spurl escapes the URL for HTML, but there are two things it can't do for
you.

**Encode values inside a string.** If `name` is `x&admin=1`, then
`set_query="q={{ name }}"` adds a second parameter, `admin`. Use the
`urlencode` filter, or pass a dictionary, which is always encoded:

```html+django
{% spurl base="/search/" set_query="q={{ name|urlencode:'' }}" %}
```

This will return `/search/?q=x%26admin%3D1`

**Decide which URLs to trust.** A URL such as `javascript:alert(1)` is
returned unchanged, and a link to it runs the script when clicked. Check
URLs that come from your users in your view, for example with Django's
`url_has_allowed_host_and_scheme()`.

## Development

To contribute, fork the repository, make your changes, add some tests,
commit, push, and open a pull request.

### How to run the tests

Spurl is tested with [pytest](https://docs.pytest.org). Clone the
repository, then run the tests with [uv](https://docs.astral.sh/uv/):

```shell
uv run -m pytest
```

To run the full matrix of supported Python and Django versions, use
[tox](https://tox.wiki):

```shell
uvx --with tox-uv tox
```

## Credits

[django-spurl](https://github.com/bashu/django-spurl/) was originally started by [Jamie Matthews](http://www.j4mie.org/) who has now unfortunately abandoned the project.

## (Un)license

This is free and unencumbered software released into the public domain.

Anyone is free to copy, modify, publish, use, compile, sell, or
distribute this software, either in source code form or as a compiled
binary, for any purpose, commercial or non-commercial, and by any means.

In jurisdictions that recognize copyright laws, the author or authors of
this software dedicate any and all copyright interest in the software to
the public domain. We make this dedication for the benefit of the public
at large and to the detriment of our heirs and successors. We intend
this dedication to be an overt act of relinquishment in perpetuity of
all present and future rights to this software under copyright law.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS
OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
IN NO EVENT SHALL THE AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
DEALINGS IN THE SOFTWARE.

For more information, please refer to http://unlicense.org/
