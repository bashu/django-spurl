from django.http import QueryDict
from django.template import Context
from django.template import Engine
from django.template import Template
from django.template import TemplateDoesNotExist
from django.template import TemplateSyntaxError

import pytest

from spurl.templatetags.spurl import convert_to_boolean


def render(template_string, dictionary=None, *, autoescape=False):
    """
    Render a template from the supplied string, with optional context data.

    This differs from Django's normal template system in that autoescaping
    is disabled by default. This is simply to make the tests below easier
    to read and write. You can re-enable the default behavior by passing True
    as the value of the autoescape parameter
    """
    context = Context(dictionary, autoescape=autoescape)
    return Template(template_string).render(context)


def test_convert_argument_value_to_boolean():
    assert convert_to_boolean(True) is True  # noqa: FBT003
    assert convert_to_boolean(False) is False  # noqa: FBT003
    assert convert_to_boolean("True") is True
    assert convert_to_boolean("true") is True
    assert convert_to_boolean("On") is True
    assert convert_to_boolean("on") is True
    assert convert_to_boolean("False") is False
    assert convert_to_boolean("false") is False
    assert convert_to_boolean("Off") is False
    assert convert_to_boolean("off") is False
    assert convert_to_boolean("randomstring") is False


def test_noargs_raises_exception():
    with pytest.raises(TemplateSyntaxError):
        render("""{% spurl %}""")


def test_malformed_args_raises_exception():
    with pytest.raises(TemplateSyntaxError):
        render("""{% spurl something %}""")


def test_passthrough():
    template = """{% spurl base="http://www.google.com" %}"""
    rendered = render(template)
    assert rendered == "http://www.google.com"


def test_url_in_variable():
    template = """{% spurl base=myurl %}"""
    data = {"myurl": "http://www.google.com"}
    rendered = render(template, data)
    assert rendered == "http://www.google.com"


def test_make_secure():
    template = """{% spurl base="http://www.google.com" secure="True" %}"""
    rendered = render(template)
    assert rendered == "https://www.google.com"


def test_make_secure_with_variable():
    template = """{% spurl base=myurl secure=is_secure %}"""
    data = {"myurl": "http://www.google.com", "is_secure": True}
    rendered = render(template, data)
    assert rendered == "https://www.google.com"


def test_make_insecure():
    template = """{% spurl base="https://www.google.com" secure="False" %}"""
    rendered = render(template)
    assert rendered == "http://www.google.com"


def test_make_insecure_with_variable():
    template = """{% spurl base=myurl secure=is_secure %}"""
    data = {"myurl": "https://www.google.com", "is_secure": False}
    rendered = render(template, data)
    assert rendered == "http://www.google.com"


@pytest.mark.parametrize(
    ("template", "data"),
    [
        ("""{% spurl base="https://www.google.com" secure="yes" %}""", {}),
        ("""{% spurl base="https://www.google.com" secure="1" %}""", {}),
        ("""{% spurl base="https://www.google.com" secure=flag %}""", {"flag": 1}),
        ("""{% spurl base="https://www.google.com" secure=missing %}""", {}),
        ("""{% spurl base="https://www.google.com" secure=flag %}""", {"flag": None}),
    ],
)
def test_invalid_secure_value_raises(template, data):
    with pytest.raises(ValueError, match="Invalid spurl secure value"):
        render(template, data)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ('"True"', "https://www.google.com"),
        ('"on"', "https://www.google.com"),
        ('"OFF"', "http://www.google.com"),
        ('"false"', "http://www.google.com"),
        ("flag", "https://www.google.com"),
    ],
)
def test_valid_secure_value(value, expected):
    template = f"""{{% spurl base="http://www.google.com" secure={value} %}}"""
    assert render(template, {"flag": True}) == expected


@pytest.mark.parametrize("argument", ["add_qurey", "argument"])
def test_unknown_argument_raises_at_compile_time(argument):
    template = f"""{{% spurl base="http://example.com/" {argument}="a=1" %}}"""
    with pytest.raises(
        TemplateSyntaxError,
        match=f"Unknown spurl argument: '{argument}'",
    ):
        Template(template)


def test_set_query_from_string():
    template = """{% spurl base="http://www.google.com" query="foo=bar&bar=foo" %}"""
    rendered = render(template)
    assert rendered == "http://www.google.com?foo=bar&bar=foo"


def test_set_query_from_string_with_variable():
    template = """{% spurl base=myurl query=myquery %}"""
    data = {"myurl": "http://www.google.com", "myquery": "foo=bar&bar=foo"}
    rendered = render(template, data)
    assert rendered == "http://www.google.com?foo=bar&bar=foo"


def test_set_query_from_dict_with_variable():
    template = """{% spurl base=myurl query=myquery %}"""
    data = {
        "myurl": "http://www.google.com",
        "myquery": {"foo": "bar", "bar": "foo"},
    }
    rendered = render(template, data)
    if "http://www.google.com?" not in rendered:
        raise AssertionError
    assert "foo=bar" in rendered
    assert "bar=foo" in rendered


def test_set_query_from_template_variables():
    template = (
        """{% spurl base=myurl query="foo={{ first_var }}&bar={{ second_var }}" %}"""
    )
    data = {
        "myurl": "http://www.google.com",
        "first_var": "bar",
        "second_var": "foo",
    }
    rendered = render(template, data)
    if "http://www.google.com?" not in rendered:
        raise AssertionError
    assert "foo=bar" in rendered
    assert "bar=foo" in rendered


def test_set_query_from_template_variables_not_double_escaped():
    template = """{% spurl base="http://www.google.com" query="{{ query }}" %}"""
    data = {"query": "foo=bar&bar=foo"}
    rendered = render(template, data)
    assert rendered == "http://www.google.com?foo=bar&bar=foo"


def test_set_query_removes_existing_query():
    template = """{% spurl base="http://www.google.com?something=somethingelse" query="foo=bar&bar=foo" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com?foo=bar&bar=foo"


def test_query_from():
    template = """{% spurl base="http://www.google.com/" query_from=url %}"""
    data = {"url": "http://example.com/some/path/?foo=bar&bar=foo"}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/?foo=bar&bar=foo"


def test_add_to_query_from_string():
    template = """{% spurl base="http://www.google.com?something=somethingelse" add_query="foo=bar&bar=foo" %}"""  # noqa: E501
    rendered = render(template)
    if "http://www.google.com?something=somethingelse" not in rendered:
        raise AssertionError
    assert "&foo=bar" in rendered
    assert "&bar=foo" in rendered


def test_add_to_query_from_dict_with_variable():
    template = """{% spurl base=myurl add_query=myquery %}"""
    data = {
        "myurl": "http://www.google.com?something=somethingelse",
        "myquery": {"foo": "bar", "bar": "foo"},
    }
    rendered = render(template, data)
    if "http://www.google.com?something=somethingelse" not in rendered:
        raise AssertionError
    assert "&foo=bar" in rendered
    assert "&bar=foo" in rendered


def test_multiple_add_query():
    template = """{% spurl base="http://www.google.com/" add_query="foo=bar" add_query="bar=baz" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com/?foo=bar&bar=baz"


def test_add_to_query_from_template_variables():
    template = """{% spurl base="http://www.google.com/?foo=bar" add_query="bar={{ var }}" %}"""  # noqa: E501
    data = {"var": "baz"}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/?foo=bar&bar=baz"


def test_add_query_from():
    template = """{% spurl base="http://www.google.com/?bla=bla&flub=flub" add_query_from=url %}"""  # noqa: E501
    data = {"url": "http://example.com/some/path/?foo=bar&bar=foo"}
    rendered = render(template, data)
    if "http://www.google.com/?bla=bla&flub=flub" not in rendered:
        raise AssertionError
    assert "&foo=bar" in rendered
    assert "&bar=foo" in rendered


def test_set_query_param_from_string():
    template = """{% spurl base="http://www.google.com?something=somethingelse" set_query="something=foo&somethingelse=bar" %}"""  # noqa: E501
    rendered = render(template)
    if "http://www.google.com?" not in rendered:
        raise AssertionError
    assert "somethingelse=bar" in rendered
    assert "something=foo" in rendered


def test_set_query_param_from_dict_with_variable():
    template = """{% spurl base=myurl set_query=myquery %}"""
    data = {
        "myurl": "http://www.google.com?something=somethingelse",
        "myquery": {"something": "foo", "somethingelse": "bar"},
    }
    rendered = render(template, data)
    if "http://www.google.com?" not in rendered:
        raise AssertionError
    assert "somethingelse=bar" in rendered
    assert "something=foo" in rendered


def test_toggle_query():
    template = """{% spurl base="http://www.google.com/?foo=bar" toggle_query="bar=first,second" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com/?foo=bar&bar=first"

    template = """{% spurl base="http://www.google.com/?foo=bar&bar=first" toggle_query="bar=first,second" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com/?foo=bar&bar=second"

    template = """{% spurl base="http://www.google.com/?foo=bar&bar=second" toggle_query="bar=first,second" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com/?foo=bar&bar=first"

    template = """{% spurl base="http://www.google.com/?foo=bar&bar=first" toggle_query=to_toggle %}"""  # noqa: E501
    data = {"to_toggle": {"bar": ("first", "second")}}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/?foo=bar&bar=second"

    template = """{% spurl base="http://www.google.com/?foo=bar&bar=second" toggle_query=to_toggle %}"""  # noqa: E501
    data = {"to_toggle": {"bar": ("first", "second")}}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/?foo=bar&bar=first"

    template = """{% spurl base="http://www.google.com/?foo=bar&bar=javascript" toggle_query=to_toggle %}"""  # noqa: E501
    data = {"to_toggle": {"bar": ("java", "javascript")}}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/?foo=bar&bar=java"


def test_multiple_set_query():
    template = """{% spurl base="http://www.google.com/?foo=test" set_query="foo=bar" set_query="bar=baz" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com/?foo=bar&bar=baz"


def test_set_query_param_from_template_variables():
    template = """{% spurl base="http://www.google.com/?foo=bar" set_query="foo={{ var }}" %}"""  # noqa: E501
    data = {"var": "baz"}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/?foo=baz"


def test_empty_parameters_preserved():
    template = """{% spurl base="http://www.google.com/?foo=bar" set_query="bar={{ emptyvar }}" %}"""  # noqa: E501
    data = {}  # does not contain and "emptyvar" key
    rendered = render(template, data)
    assert rendered == "http://www.google.com/?foo=bar&bar="


def test_none_values_are_removed_when_setting_query():
    template = """{% spurl base="http://www.google.com/?foo=bar" set_query="bar={{ nonevar|default_if_none:'' }}" %}"""  # noqa: E501
    data = {"nonevar": None}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/?foo=bar&bar="


def test_set_query_from():
    template = """{% spurl base="http://www.google.com?bla=bla&foo=something" set_query_from=url %}"""  # noqa: E501
    data = {"url": "http://example.com/some/path?foo=bar&bar=foo"}
    rendered = render(template, data)
    if "http://www.google.com?" not in rendered:
        raise AssertionError
    assert "bla=bla" in rendered
    assert "foo=bar" in rendered
    assert "bar=foo" in rendered


@pytest.mark.parametrize(
    ("argument", "value", "expected"),
    [
        ("query", {"self": "1"}, "/x?self=1"),
        ("add_query", {"self": "1"}, "/x?a=0&self=1"),
        ("add_query", "self=1", "/x?a=0&self=1"),
        ("add_query_from", "/y?self=1", "/x?a=0&self=1"),
        ("set_query", {"self": "1"}, "/x?a=0&self=1"),
        ("set_query", "self=1", "/x?a=0&self=1"),
        ("set_query_from", "/y?self=1", "/x?a=0&self=1"),
        ("query", {1: "x"}, "/x?1=x"),
        ("add_query", {1: "x"}, "/x?a=0&1=x"),
        ("set_query", {1: "x"}, "/x?a=0&1=x"),
    ],
)
def test_any_query_parameter_name_is_accepted(argument, value, expected):
    template = f"""{{% spurl base="/x?a=0" {argument}=value %}}"""

    rendered = render(template, {"value": value})

    assert rendered == expected


@pytest.mark.parametrize(
    ("argument", "expected"),
    [
        ("query", "/x?a=1&a=2&b=3"),
        ("add_query", "/x?a=0&a=1&a=2&b=3"),
        ("set_query", "/x?a=1&a=2&b=3"),
    ],
)
def test_repeated_request_parameters_are_preserved(argument, expected):
    template = f"""{{% spurl base="/x?a=0" {argument}=value %}}"""

    rendered = render(template, {"value": QueryDict("a=1&a=2&b=3")})

    assert rendered == expected


@pytest.mark.parametrize(
    ("argument", "value", "expected"),
    [
        ("add_query", "a=2&b=3&a=4", "/x?a=1&c=0&a=2&b=3&a=4"),
        ("add_query_from", "/y?a=2&b=3&a=4", "/x?a=1&c=0&a=2&b=3&a=4"),
        ("set_query", "a=2&b=3&a=4", "/x?c=0&a=2&b=3&a=4"),
        ("set_query_from", "/y?a=2&b=3&a=4", "/x?c=0&a=2&b=3&a=4"),
    ],
)
def test_repeated_parameters_are_preserved(argument, value, expected):
    template = f"""{{% spurl base="/x?a=1&c=0" {argument}=value %}}"""

    rendered = render(template, {"value": value})

    assert rendered == expected


@pytest.mark.parametrize(
    ("argument", "value"),
    [
        ("add_query", "flag"),
        ("add_query_from", "/y?flag"),
        ("set_query", "flag"),
        ("set_query_from", "/y?flag"),
    ],
)
def test_parameter_without_value_is_accepted(argument, value):
    template = f"""{{% spurl base="/x?a=0" {argument}=value %}}"""

    rendered = render(template, {"value": value})

    assert rendered == "/x?a=0&flag"


@pytest.mark.parametrize(
    ("argument", "value"),
    [
        ("add_query", ""),
        ("add_query_from", "/y"),
        ("set_query", ""),
        ("set_query_from", "/y"),
    ],
)
def test_empty_input_leaves_query_unchanged(argument, value):
    template = f"""{{% spurl base="/x?a=1;b=x/y" {argument}=value %}}"""

    rendered = render(template, {"value": value})

    assert rendered == "/x?a=1;b=x/y"


def test_none_values_are_removed_when_adding_query():
    template = """{% spurl base="http://www.google.com/?foo=bar" add_query="bar={{ nonevar|default_if_none:'' }}" %}"""  # noqa: E501
    data = {"nonevar": None}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/?foo=bar&bar="


def test_remove_from_query():
    template = """{% spurl base="http://www.google.com/?foo=bar&bar=baz" remove_query_param="foo" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com/?bar=baz"


def test_remove_except_from_query():
    template = """{% spurl base="http://www.google.com/?foo=bar&bar=baz&baz=foo" remove_query_params_except="baz" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com/?baz=foo"


def test_remove_except_from_query_with_template_variable():
    template = """{% spurl base="http://www.google.com/?foo=bar&bar=baz&baz=foo" remove_query_params_except="{{ baz }}" %}"""  # noqa: E501
    data = {"baz": "baz"}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/?baz=foo"


def test_remove_from_query_with_value():
    template = """{% spurl base="http://www.google.com/?foo=bar&bar=baz&bar=foo" remove_query_param="bar=foo" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com/?foo=bar&bar=baz"


def test_remove_multiple_from_query_with_value():
    template = """{% spurl base="http://www.google.com/?foo=bar&bar=baz&bar=foo&foo=baz" remove_query_param="bar=foo" remove_query_param="foo=baz" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com/?foo=bar&bar=baz"


def test_remove_multiple_params():
    template = """{% spurl base="http://www.google.com/?foo=bar&bar=baz" remove_query_param="foo" remove_query_param="bar" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com/"


def test_remove_from_query_with_value_from_template_variable():
    template = """{% spurl base="http://www.google.com/?foo=bar&bar=baz&bar=foo&foo=baz" remove_query_param="{{ foo }}={{ baz }}" remove_query_param="{{ bar }}={{ foo }}" %}"""  # noqa: E501
    data = {"foo": "foo", "bar": "bar", "baz": "baz"}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/?foo=bar&bar=baz"


def test_remove_param_from_template_variable():
    template = """{% spurl base="http://www.google.com/?foo=bar&bar=baz" remove_query_param="{{ foo }}" remove_query_param="{{ bar }}" %}"""  # noqa: E501
    data = {"foo": "foo", "bar": "bar"}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/"


def test_override_scheme():
    template = """{% spurl base="http://google.com" scheme="ftp" %}"""
    rendered = render(template)
    assert rendered == "ftp://google.com"


def test_scheme_without_host():
    template = """{% spurl base="/foo/bar" scheme="https" %}"""
    rendered = render(template)
    assert rendered == "https:///foo/bar"


def test_scheme_from():
    template = (
        """{% spurl base="http://www.google.com/?bla=bla&foo=bar" scheme_from=url %}"""
    )
    data = {"url": "https://example.com/some/path/?foo=bar&bar=foo"}
    rendered = render(template, data)
    assert rendered == "https://www.google.com/?bla=bla&foo=bar"


def test_override_host():
    template = (
        """{% spurl base="http://www.google.com/some/path/" host="www.example.com" %}"""
    )
    rendered = render(template)
    assert rendered == "http://www.example.com/some/path/"


def test_host_from():
    template = (
        """{% spurl base="http://www.google.com/?bla=bla&foo=bar" host_from=url %}"""
    )
    data = {"url": "https://example.com/some/path/?foo=bar&bar=foo"}
    rendered = render(template, data)
    assert rendered == "http://example.com/?bla=bla&foo=bar"


def test_override_path():
    template = """{% spurl base="http://www.google.com/some/path/" path="/another/different/one/" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com/another/different/one/"


def test_path_from():
    template = """{% spurl base="http://www.google.com/original/?bla=bla&foo=bar" path_from=url %}"""  # noqa: E501
    data = {"url": "https://example.com/some/path/?foo=bar&bar=foo"}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/some/path/?bla=bla&foo=bar"


def test_add_path():
    template = (
        """{% spurl base="http://www.google.com/some/path/" add_path="another/" %}"""
    )
    rendered = render(template)
    assert rendered == "http://www.google.com/some/path/another/"


def test_multiple_add_path():
    template = """{% spurl base="http://www.google.com/" add_path="some" add_path="another/" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com/some/another/"


def test_multiple_add_path_from_template_variables():
    """Usage example for building media urls"""
    template = """{% spurl base=STATIC_URL add_path="javascript" add_path="lib" add_path="jquery.js" %}"""  # noqa: E501
    data = {"STATIC_URL": "http://cdn.example.com"}
    rendered = render(template, data)
    assert rendered == "http://cdn.example.com/javascript/lib/jquery.js"


def test_add_path_from():
    template = """{% spurl base="http://www.google.com/original/?bla=bla&foo=bar" add_path_from=url %}"""  # noqa: E501
    data = {"url": "https://example.com/some/path/?foo=bar&bar=foo"}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/original/some/path/?bla=bla&foo=bar"


def test_override_fragment():
    template = """{% spurl base="http://www.google.com/#somefragment" fragment="someotherfragment" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com/#someotherfragment"


def test_fragment_from():
    template = """{% spurl base="http://www.google.com/?bla=bla&foo=bar#fragment" fragment_from=url %}"""  # noqa: E501
    data = {"url": "https://example.com/some/path/?foo=bar&bar=foo#newfragment"}
    rendered = render(template, data)
    assert rendered == "http://www.google.com/?bla=bla&foo=bar#newfragment"


def test_override_port():
    template = """{% spurl base="http://www.google.com:80" port="8080" %}"""
    rendered = render(template)
    assert rendered == "http://www.google.com:8080"


def test_port_from():
    template = """{% spurl base="http://www.google.com:8000/?bla=bla&foo=bar" port_from=url %}"""  # noqa: E501
    data = {"url": "https://example.com:8888/some/path/?foo=bar&bar=foo"}
    rendered = render(template, data)
    assert rendered == "http://www.google.com:8888/?bla=bla&foo=bar"


def test_build_complete_url():
    template = """{% spurl scheme="http" host="www.google.com" path="/some/path/" port="8080" fragment="somefragment" %}"""  # noqa: E501
    rendered = render(template)
    assert rendered == "http://www.google.com:8080/some/path/#somefragment"


def test_sensible_defaults():
    template = """{% spurl path="/some/path/" %}"""
    rendered = render(template)
    assert rendered == "/some/path/"

    template = """{% spurl path="/some/path/" host="www.google.com" %}"""
    rendered = render(template)
    assert rendered == "http://www.google.com/some/path/"


def test_autoescaping():
    template = """{% spurl base="http://www.google.com" query="a=b" add_query="c=d" add_query="e=f" fragment="frag" %}"""  # noqa: E501
    rendered = render(
        template,
        autoescape=True,
    )  # Ordinarily, templates will be autoescaped by default
    assert rendered == "http://www.google.com?a=b&amp;c=d&amp;e=f#frag"


def test_disable_autoescaping_with_parameter():
    template = """{% spurl base="http://www.google.com" query="a=b" add_query="c=d" autoescape="False" %}"""  # noqa: E501
    rendered = render(template, autoescape=True)
    assert rendered == "http://www.google.com?a=b&c=d"


@pytest.mark.parametrize(
    ("value", "template_autoescape", "expected"),
    [
        ("flag_off", True, "/x?a=1&b=2"),
        ('"OFF"', True, "/x?a=1&b=2"),
        ("flag_on", False, "/x?a=1&amp;b=2"),
        ('"true"', False, "/x?a=1&amp;b=2"),
        ('"On"', False, "/x?a=1&amp;b=2"),
    ],
)
def test_valid_autoescape_value_overrides_template(
    value,
    template_autoescape,
    expected,
):
    template = f"""{{% spurl base="/x?a=1&b=2" autoescape={value} %}}"""
    data = {"flag_on": True, "flag_off": False}

    rendered = render(template, data, autoescape=template_autoescape)

    assert rendered == expected


@pytest.mark.parametrize("value", ["missing", '"yes"', '"1"', "number", "nothing"])
def test_invalid_autoescape_value_raises(value):
    template = f"""{{% spurl base="/x" autoescape={value} %}}"""

    with pytest.raises(
        ValueError,
        match=r"Invalid spurl autoescape value: .* Use True, False, 'true', 'on', ",
    ):
        render(template, {"number": 1, "nothing": None}, autoescape=True)


def test_url_as_template_variable():
    template = """{% spurl base="http://www.google.com" as foo %}The url is {{ foo }}"""
    rendered = render(template)
    assert rendered == "The url is http://www.google.com"


def test_reversing_inside_spurl_tag():
    template = (
        r"""{% spurl base="http://www.google.com/" path="{\% url 'test' %\}" %}"""
    )
    template = (
        r"""{% spurl base="http://www.google.com/" path="{\% url 'test' %\}" %}"""
    )
    rendered = render(template)
    assert rendered == "http://www.google.com/test/"

    template = (
        r"""{% spurl base="http://www.google.com/" query="next={\% url 'test' %\}" %}"""
    )
    rendered = render(template)
    assert rendered == "http://www.google.com/?next=/test/"


def test_xzibit():
    template = r"""Yo dawg, the URL is: {% spurl base="http://www.google.com/" query="foo={\% spurl base='http://another.com' secure='true' %\}" %}"""  # noqa: E501
    rendered = render(template)
    assert (
        rendered
        == "Yo dawg, the URL is: http://www.google.com/?foo=https://another.com"
    )


def test_none_as_base_gives_empty_url():
    assert render("""{% spurl base=value %}""", {"value": None}) == ""


@pytest.mark.parametrize(
    ("argument", "expected"),
    [
        ("query", "http://example.com/x"),
        ("add_query", "http://example.com/x?a=1"),
        ("set_query", "http://example.com/x?a=1"),
        ("toggle_query", "http://example.com/x?a=1"),
        ("remove_query_param", "http://example.com/x?a=1"),
        ("path_from", "http://example.com?a=1"),
    ],
)
def test_none_means_empty_value(argument, expected):
    template = f"""{{% spurl base="http://example.com/x?a=1" {argument}=value %}}"""

    rendered = render(template, {"value": None})

    assert rendered == expected


@pytest.mark.parametrize("argument", ["scheme", "host", "port"])
@pytest.mark.parametrize("value", ['""', "nothing", "missing"])
def test_empty_scheme_host_and_port_leave_url_unchanged(argument, value):
    template = f"""{{% spurl base="https://example.com:8000/x" {argument}={value} %}}"""

    rendered = render(template, {"nothing": None})

    assert rendered == "https://example.com:8000/x"


@pytest.mark.parametrize("argument", ["scheme_from", "host_from"])
def test_url_without_scheme_and_host_leaves_them_unchanged(argument):
    template = f"""{{% spurl base="https://example.com:8000/x" {argument}="/y" %}}"""

    rendered = render(template)

    assert rendered == "https://example.com:8000/x"


def test_invalid_port_raises():
    with pytest.raises(ValueError, match="abc"):
        render("""{% spurl base="https://example.com/" port="abc" %}""")


def render_file(template_name, templates, dictionary=None):
    """Render one of the templates given as a name to source mapping."""
    engine = Engine(
        builtins=["spurl.templatetags.spurl"],
        loaders=[("django.template.loaders.locmem.Loader", templates)],
    )
    return engine.get_template(template_name).render(Context(dictionary))


@pytest.mark.parametrize("included", ["shop/path.txt", "./path.txt"])
def test_embedded_include(included):
    templates = {
        "shop/page.html": (
            rf"""{{% spurl base="{{\% include '{included}' %\}}" add_query="a=1" %}}"""
        ),
        "shop/path.txt": "/items/{{ item }}",
    }

    rendered = render_file("shop/page.html", templates, {"item": 5})

    assert rendered == "/items/5?a=1"


def test_embedded_include_of_missing_template_raises():
    templates = {
        "page.html": r"""{% spurl base="{\% include 'missing.txt' %\}" %}""",
    }

    with pytest.raises(TemplateDoesNotExist, match=r"missing\.txt"):
        render_file("page.html", templates)


def test_auth_with_username_and_password():
    template = """{% spurl base=myurl auth=auth %}"""
    data = {"myurl": "https://www.google.com", "auth": "user:pass"}
    rendered = render(template, data)
    assert rendered == "https://user:pass@www.google.com"


# No spaces: urlobject 3.1 rejects them in a host.
INJECTED = "x{{secret}}{{items.0}}"


@pytest.mark.parametrize(
    "template",
    [
        """{% spurl base=user_value %}""",
        """{% spurl base="http://www.google.com/" path=user_value %}""",
        """{% spurl base="http://www.google.com/" add_path=user_value %}""",
        """{% spurl base="http://www.google.com/" host=user_value %}""",
        """{% spurl base="http://www.google.com/" auth=user_value %}""",
        """{% spurl base="http://www.google.com/" fragment=user_value %}""",
        """{% spurl base="http://www.google.com/" query=user_value %}""",
        """{% spurl base="http://www.google.com/" add_query=user_value %}""",
        """{% spurl base="http://www.google.com/" set_query=user_value %}""",
        """{% spurl base="http://www.google.com/?a=1" toggle_query=user_value %}""",
        """{% spurl base="http://www.google.com/" query="q="|add:user_value %}""",
    ],
)
def test_values_from_variables_are_not_rendered_as_templates(template):
    data = {
        "user_value": f"q={INJECTED},y",
        "secret": "s3cr3t-token",
        "items": ["leaked-item"],
    }

    rendered = render(template, data)

    assert "s3cr3t-token" not in rendered
    assert "leaked-item" not in rendered


def test_remove_query_param_from_variable_is_not_rendered():
    template = """{% spurl base="http://www.google.com/?a=1" remove_query_param=user_value %}"""  # noqa: E501
    data = {"user_value": "{{ name }}", "name": "a"}

    rendered = render(template, data)

    assert rendered == "http://www.google.com/?a=1"
