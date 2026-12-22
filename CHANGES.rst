Changes
-------

0.7.0 (2026-12-22)
~~~~~~~~~~~~~~~~~~

* **Breaking:** an unknown argument, such as a misspelled ``add_qurey``,
  raises ``TemplateSyntaxError``. Before, it was skipped with only a
  ``SpurlWarning``, and the URL came out unchanged (#38).
* **Breaking:** a ``secure`` value other than a boolean or
  ``true``/``on``/``false``/``off`` (in any case) raises ``ValueError``.
  Before, it meant ``http`` with only a ``SpurlWarning``. This includes
  missing variables (#38).
* **Breaking, security:** an ``autoescape`` value other than a boolean or
  ``true``/``on``/``false``/``off`` (in any case) raises ``ValueError``.
  Before, any other value, including a missing variable, ``1`` or ``"yes"``,
  silently turned HTML escaping off. If the URL contained user input, this
  allowed cross-site scripting (XSS). To turn escaping off on purpose, pass
  ``False`` or ``"False"``.
* **Breaking:** ``add_query``, ``add_query_from``, ``set_query`` and
  ``set_query_from`` keep repeated parameters from strings and URLs, in their
  original order. Before, only the last value was kept: ``add_query="a=2&a=3"``
  added just ``a=3``. To get a single value, pass the parameter once.
* **Breaking:** ``None`` means an empty value in every argument except
  ``secure`` and ``autoescape``, which raise ``ValueError``. Before, ``base``,
  ``query``, ``path_from`` and ``add_path_from`` put the word ``None`` into the
  URL, and many other arguments raised ``TypeError`` or ``AttributeError``.
* **Breaking:** an empty ``scheme``, ``host`` or ``port`` leaves that part of the
  URL as it is, and so do ``scheme_from`` and ``host_from`` if the other URL has
  no scheme or host. Before, an empty scheme silently turned ``https`` into
  ``http``, and an empty host could give a broken URL. To switch to ``http`` on
  purpose, use ``scheme="http"`` or ``secure="False"``.
* ``SpurlWarning`` is no longer emitted. The class is kept, so warning
  filters that name it keep working.
* Fix ``TypeError`` in ``query``, ``add_query``, ``add_query_from``,
  ``set_query`` and ``set_query_from`` when a parameter is named ``self``.
  A visitor could trigger it by adding ``?self=1`` to the address of a page
  that passes the request URL to the tag. Dictionaries with integer keys now
  work too.
* Require ``urlobject`` 2.4.3 or later. With 2.4.0 – 2.4.2,
  ``remove_query_param="name=value"`` raised ``AttributeError``.
* Fix ``AttributeError`` when a string argument contains an embedded
  ``{\% include %\}`` tag. Relative paths work too.
* An argument named ``argument`` raises ``TemplateSyntaxError`` like any other
  unknown argument. Before, it raised ``TypeError`` when the page was rendered.

0.6.11 (2026-11-30)
~~~~~~~~~~~~~~~~~~~

* Warn with ``SpurlWarning`` about unknown arguments and about ``secure``
  values other than booleans and ``true``/``on``/``false``/``off``. Both are
  still ignored or treated as false; spurl 0.7.0 will raise errors (#38).
* Switch the build backend from setuptools to hatchling.
* Move the package to a ``src`` layout and the tests out of the package.

0.6.10 (2026-11-30)
~~~~~~~~~~~~~~~~~~~

* **Security:** values that come from template variables, or that pass
  through a filter, are no longer rendered as templates. Before, a
  user-controlled value passed to ``{% spurl %}`` could read any variable
  in the template context and run template tags against it (#37). Embedded
  template tags in string literals written in the template, such as
  ``path="{\% url 'home' %\}"``, keep working.

0.6.9 (2026-11-09)
~~~~~~~~~~~~~~~~~~

* Drop support for Python < 3.11 and Django < 5.2.
* Add support for Python 3.11 – 3.15 and Django 5.2, 6.0 and 6.1.
* Remove deprecated code and the unused ``six`` dependency.
* Migrate packaging from ``setup.py`` / ``setup.cfg`` to ``pyproject.toml``.
* Switch test suite from ``nose`` to ``pytest``.
* Replace Travis CI with GitHub Actions.

0.6.8 (2021-11-15)
~~~~~~~~~~~~~~~~~~

* Fix ``toggle_query`` support when one word is a fragment of the other.

0.6.7 (2020-05-22)
~~~~~~~~~~~~~~~~~~

* Fixed MANIFEST.in

0.6.6 (2019-03-29)
~~~~~~~~~~~~~~~~~~

* Added support for an except clause to remove all but specifed query vars.
* Added support for removing a single value with ``remove_query_param="key=value"`` (#7, thanks Ed Stafford).

0.6.5 (2018-05-09)
~~~~~~~~~~~~~~~~~~

* Added support for Django 2.x and dropped support for older and
  non-LTS version of Django.

0.6.4 (2015-12-26)
~~~~~~~~~~~~~~~~~~

* Getting ready for Django 1.10 release.
* Dropped support for Django 1.3 and older.

0.6.3 (2015-12-17)
~~~~~~~~~~~~~~~~~~

* Django 1.9 compatible (Albert Koch)

0.6.2 (2015-09-17)
~~~~~~~~~~~~~~~~~~

* Add support for template variables to ``remove_query_param``.
* Handle auth parameters to be able to add username:password to URLs.

0.6.1 (2015-07-14)
~~~~~~~~~~~~~~~~~~

* Python 3 compatible!

0.6.0 (2012-02-23)
~~~~~~~~~~~~~~~~~~

* Upgrade URLObject dependency to 2.0

0.5.0 (2011-12-14)
~~~~~~~~~~~~~~~~~~

* Fix typos in changelog.
* Add family of arguments (\ ``_from``\ ) for combining URLs.
* Add ``toggle_query`` argument.

0.4.0 (2011-12-07)
~~~~~~~~~~~~~~~~~~

* Upgrade URLObject dependency to 0.6.0
* Add ``remove_query_param`` argument.
* Add support for template tags embedded within argument values.
* Extensive refactoring.

0.3.0 (2011-08-18)
~~~~~~~~~~~~~~~~~~

* Add ``set_query`` argument.

0.2.0 (2011-08-08)
~~~~~~~~~~~~~~~~~~

* Add ``as`` argument to insert generated URL into template context.

0.1.0 (2011-07-29)
~~~~~~~~~~~~~~~~~~

* Initial release.
