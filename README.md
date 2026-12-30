# django-compact-uuid

[![Tests](https://github.com/ArchiveBox/django-compact-uuid/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-compact-uuid/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

🔑 Wagtail, a publishing system built on Django, gives each page a **translation key**. Translations of the same page share this identifier, called a UUID. Here the home page’s key appears first with hyphens, then as 32 hexadecimal digits. Both values still identify the same page.

![Comparing the Wagtail home page’s translation key with its compact form](docs/images/home.png)

For a single label, Python’s `value.hex` gives you the shorter spelling. If you need that spelling in URLs, templates and logs, `CompactUUID` makes it the default whenever Python turns the UUID into text.

```sh
uv add git+https://github.com/ArchiveBox/django-compact-uuid.git
```

```mermaid
flowchart LR
    A["uuid7()"] --> B["CompactUUID"]
    B -->|str| C["32 hex digits"]
    B -->|UUIDField| D["Database UUID"]
```

For new records, `uuid7()` generates an identifier that starts with the creation time. This makes IDs easy to sort by time.

![Generating a UUID and checking its version in the Django shell](docs/images/uuid7.png)

Use `CompactUUIDField` in a model to get compact UUIDs back from the database. Django serializes the field as `django.db.models.UUIDField` in migrations.

```python
from django_compact_uuid import CompactUUIDField, uuid7

token = CompactUUIDField(default=uuid7, editable=False)
```

Call `compact_uuid(value)` to convert a UUID or a string with or without hyphens.

If you only have the last 12 digits from a log, importing this package adds a `__suffix` filter to Django UUID fields on SQLite and PostgreSQL. Here `Page.objects.filter(translation_key__suffix=suffix)` finds the home page. Several pages can share a suffix, so check the full key before editing a record.

![Finding Home at /home/ from the last 12 digits of its translation key](docs/images/suffix.png)

See Django’s [UUIDField](https://docs.djangoproject.com/en/5.2/ref/models/fields/#uuidfield), [Wagtail translations](https://docs.wagtail.org/en/stable/advanced_topics/i18n.html) and [ArchiveBox’s model fields](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/base_models/models.py). On Python versions before 3.14, this library uses uuid7 ([PyPI](https://pypi.org/project/uuid7/), [GitHub](https://github.com/stevesimmons/uuid7)).
