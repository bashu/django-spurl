import re

from django.conf import settings
from django.template import Library
from django.template import Node
from django.template import Origin
from django.template import Template
from django.template import TemplateSyntaxError
from django.template.base import DebugLexer
from django.template.base import Lexer
from django.template.base import Parser
from django.template.defaulttags import kwarg_re
from django.utils.encoding import smart_str
from django.utils.html import escape

from urlobject import URLObject
from urlobject.query_string import QueryString

register = Library()

TRUE_RE = re.compile(r"^(true|on)$", flags=re.IGNORECASE)
FALSE_RE = re.compile(r"^(false|off)$", flags=re.IGNORECASE)


class SpurlWarning(FutureWarning):
    """Warned about input that 0.6.11 accepted and 0.7.0 rejects.

    Spurl no longer emits it. The class stays so that warning filters
    naming it keep working.
    """


def convert_to_boolean(string_or_boolean):
    if isinstance(string_or_boolean, bool):
        return string_or_boolean
    if isinstance(string_or_boolean, str):
        return bool(TRUE_RE.match(string_or_boolean))
    return None


def parse_boolean_argument(argument: str, value: object) -> bool:
    """Return the boolean value of a tag argument.

    Raise ValueError for anything but booleans and the strings "true", "on",
    "false" and "off" in any case. A missing template variable arrives here
    as an empty string, so it is rejected too.
    """
    is_valid = isinstance(value, bool) or (
        isinstance(value, str) and bool(TRUE_RE.match(value) or FALSE_RE.match(value))
    )

    if not is_valid:
        msg = (
            f"Invalid spurl {argument} value: {value!r}. "
            "Use True, False, 'true', 'on', 'false' or 'off'."
        )
        raise ValueError(msg)

    return bool(convert_to_boolean(value))


class SpurlURLBuilder:
    def __init__(self, args, context, tags, filters, origin):
        self.args = args
        self.context = context
        self.tags = tags
        self.filters = filters
        self.origin = origin
        self.autoescape = self.context.autoescape
        self.url = URLObject()
        self.render_embedded = False

    def build(self):
        for argument, value in self.args:
            self.apply_argument(argument, value)

        self.set_sensible_defaults()

        url = str(self.url)

        if self.autoescape:
            url = escape(url)

        return url

    def apply_argument(self, argument, value):
        argument = smart_str(argument, "ascii")
        handler_name = f"handle_{argument}"
        handler = getattr(self, handler_name, None)

        if handler is not None:
            # Only a plain string literal written in the template may contain
            # embedded template tags. Values from variables or filters can carry
            # user input and must never be rendered as templates (issue #37).
            self.render_embedded = isinstance(value.var, str) and not value.filters
            value = value.resolve(self.context)

            # Django resolves a missing variable to an empty string. None, such
            # as an unfilled model field, means the same.
            if value is None:
                value = ""

            handler(value)

    def handle_base(self, value):
        base = self.prepare_value(value)
        self.url = URLObject(base)

    def handle_auth(self, value):
        auth = self.prepare_value(value)
        self.url = self.url.with_auth(*auth.split(":", 1))

    def handle_secure(self, value):
        scheme = "https" if parse_boolean_argument("secure", value) else "http"
        self.url = self.url.with_scheme(scheme)

    def handle_query(self, value):
        query = self.prepare_value(value)
        if isinstance(query, dict):
            # Pass a plain copy: urlobject reads a positional QueryDict through
            # items(), which drops all but the last value of each parameter.
            query = QueryString().set_params({**query})
        self.url = self.url.with_query(QueryString(query))

    def handle_query_from(self, value):
        url = URLObject(value)
        self.url = self.url.with_query(url.query)

    def handle_add_query(self, value):
        query_to_add = self.prepare_value(value)
        if isinstance(query_to_add, str):
            self.url = self.url.add_query_params(QueryString(query_to_add).list)
        else:
            # A plain copy keeps repeated QueryDict values, see handle_query.
            self.url = self.url.add_query_params({**query_to_add})

    def handle_add_query_from(self, value):
        url = URLObject(value)
        self.url = self.url.add_query_params(url.query.list)

    def handle_set_query(self, value):
        query_to_set = self.prepare_value(value)
        if isinstance(query_to_set, str):
            self.replace_query_params(QueryString(query_to_set))
        else:
            # A plain copy keeps repeated QueryDict values, see handle_query.
            self.url = self.url.set_query_params({**query_to_set})

    def handle_set_query_from(self, value):
        url = URLObject(value)
        self.replace_query_params(url.query)

    def replace_query_params(self, new_query: QueryString) -> None:
        """Replace parameters of the current URL with those of the new query.

        Repeated parameters are kept. set_query_params() cannot be used here:
        it would leave only the last value of each parameter.
        """
        new_params = new_query.list

        # Removing parameters re-encodes the whole query, so leave it alone
        # when there is nothing to replace.
        if not new_params:
            return

        names = [name for name, _ in new_params]
        query = self.url.query.del_params(names).add_params(new_params)
        self.url = self.url.with_query(query)

    def handle_remove_query_param(self, value):
        query_to_remove = self.prepare_value(value)
        if "=" in query_to_remove:
            k, v = query_to_remove.split("=", 1)
            self.url = self.url.del_query_param_value(k, v)
        else:
            self.url = self.url.del_query_param(query_to_remove)

    def handle_remove_query_params_except(self, value):
        params_to_keep = self.prepare_value(value).split(" ")
        params_to_remove = [
            pair[0] for pair in self.url.query_list if pair[0] not in params_to_keep
        ]
        self.url = self.url.with_query(self.url.query.del_params(params_to_remove))

    def handle_toggle_query(self, value):
        query_to_toggle = self.prepare_value(value)
        if isinstance(query_to_toggle, str):
            query_to_toggle = QueryString(query_to_toggle).dict
        current_query = self.url.query.dict
        for key, values in list(query_to_toggle.items()):
            first, second = values.split(",") if isinstance(values, str) else values
            if key in current_query and first == current_query[key]:
                self.url = self.url.set_query_param(key, second)
            else:
                self.url = self.url.set_query_param(key, first)

    def handle_scheme(self, value):
        # Without a scheme the URL would fall back to http, even from https.
        if value:
            self.url = self.url.with_scheme(value)

    def handle_scheme_from(self, value):
        url = URLObject(value)
        if url.scheme:
            self.url = self.url.with_scheme(url.scheme)

    def handle_host(self, value):
        host = self.prepare_value(value)
        if host:
            self.url = self.url.with_hostname(host)

    def handle_host_from(self, value):
        url = URLObject(value)
        if url.hostname:
            self.url = self.url.with_hostname(url.hostname)

    def handle_path(self, value):
        path = self.prepare_value(value)
        self.url = self.url.with_path(path)

    def handle_path_from(self, value):
        url = URLObject(value)
        self.url = self.url.with_path(url.path)

    def handle_add_path(self, value):
        path_to_add = self.prepare_value(value)
        self.url = self.url.add_path(path_to_add)

    def handle_add_path_from(self, value):
        url = URLObject(value)
        path_to_add = url.path
        if path_to_add.startswith("/"):
            path_to_add = path_to_add[1:]
        self.url = self.url.add_path(path_to_add)

    def handle_fragment(self, value):
        fragment = self.prepare_value(value)
        self.url = self.url.with_fragment(fragment)

    def handle_fragment_from(self, value):
        url = URLObject(value)
        self.url = self.url.with_fragment(url.fragment)

    def handle_port(self, value):
        if value != "":
            self.url = self.url.with_port(int(value))

    def handle_port_from(self, value):
        url = URLObject(value)
        self.url = self.url.with_port(url.port)

    def handle_autoescape(self, value):
        self.autoescape = parse_boolean_argument("autoescape", value)

    def set_sensible_defaults(self):
        if self.url.hostname and not self.url.scheme:
            self.url = self.url.with_scheme("http")

    def prepare_value(self, value):
        """Prepare a value by unescaping embedded template tags
        and rendering through Django's template system.

        Only string literals written in the template are rendered."""
        if isinstance(value, str) and self.render_embedded:
            value = self.render_template(self.unescape_tags(value))
        return value

    def unescape_tags(self, template_string):
        r"""Spurl allows the use of templatetags inside templatetags, if
        the inner templatetags are escaped - {\% and %\}"""
        return template_string.replace(r"{\%", "{%").replace(r"%\}", "%}")

    def compile_string(self, template_string, origin, *, template_debug=False):
        """Re-implementation of django.template.base.compile_string
        that takes into account the tags and filter of the parser
        that rendered the parent template"""
        if template_debug is True:
            lexer_class, parser_class = DebugLexer, Parser
        else:
            lexer_class, parser_class = Lexer, Parser
        lexer = lexer_class(template_string)
        parser = parser_class(lexer.tokenize(), origin=origin)

        # Attach the tags and filters from the parent parser
        parser.tags = self.tags
        parser.filters = self.filters

        return parser.parse()

    def render_template(self, template_string):
        """Used to render an "inner" template, ie one which
        is passed as an argument to spurl"""
        original_autoescape = self.context.autoescape
        self.context.autoescape = False

        template = Template("")
        template_debug = getattr(
            settings,
            "TEMPLATE_DEBUG",
            template.engine.debug if hasattr(template, "engine") else False,
        )
        # Relative paths in embedded tags resolve against the parent template.
        # The name differs from the parent's, otherwise Django would report
        # positions inside this string as positions in the parent template.
        origin = Origin(
            template_string,
            template_name=self.origin.template_name,
            loader=self.origin.loader,
        )

        template.nodelist = self.compile_string(
            template_string,
            origin,
            template_debug=template_debug,
        )

        rendered = template.render(self.context)
        self.context.autoescape = original_autoescape
        return rendered


class SpurlNode(Node):
    def __init__(self, args, tags, filters, asvar=None):
        self.args = args
        self.asvar = asvar
        self.tags = tags
        self.filters = filters

    def render(self, context):
        builder = SpurlURLBuilder(
            self.args,
            context,
            self.tags,
            self.filters,
            self.origin,
        )
        url = builder.build()

        if self.asvar:
            context[self.asvar] = url
            return ""

        return url


@register.tag
def spurl(parser, token):
    _, *bits = token.split_contents()
    if not bits:
        msg = "'spurl' takes at least one argument"
        raise TemplateSyntaxError(msg)

    args = []
    asvar = None

    if len(bits) > 1 and bits[-2] == "as":
        asvar = bits[-1]
        bits = bits[:-2]

    for bit in bits:
        name, value = kwarg_re.match(bit).groups()
        if not (name and value):
            msg = "Malformed arguments to spurl tag"
            raise TemplateSyntaxError(msg)

        if not hasattr(SpurlURLBuilder, f"handle_{name}"):
            msg = f"Unknown spurl argument: {name!r}"
            raise TemplateSyntaxError(msg)

        args.append((name, parser.compile_filter(value)))
    return SpurlNode(args, parser.tags, parser.filters, asvar)
