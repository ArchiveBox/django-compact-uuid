# django-compact-uuid

[![Tests](https://github.com/ArchiveBox/django-compact-uuid/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-compact-uuid/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

🔑 Generate UUIDv7 values and display them as 32 hexadecimal digits without hyphens. `CompactUUID` is a `uuid.UUID` subclass, so you can use the same value in Django queries and URLs.

![Generating and reading a compact UUIDv7 in the Django shell](docs/images/uuid7.png)

```sh
uv add git+https://github.com/ArchiveBox/django-compact-uuid.git
```

```mermaid
flowchart LR
    A["uuid7()"] --> B["CompactUUID"]
    B -->|str| C["32 hex digits"]
    B -->|UUIDField| D["Database UUID"]
```

Use `CompactUUIDField` in a model to get compact UUIDs back from the database. Django serializes the field as `django.db.models.UUIDField` in migrations.

```python
from django_compact_uuid import CompactUUIDField, uuid7

token = CompactUUIDField(default=uuid7, editable=False)
```

Call `compact_uuid(value)` to convert a UUID or a string with or without hyphens.

Importing the package registers the `__suffix` lookup on Django UUID fields. It matches the last 12 hexadecimal digits on SQLite and PostgreSQL. Here the Django shell annotates a permission with the token generated above and retrieves it by suffix.

![Looking up an annotated Django permission by the last 12 digits of its UUID](docs/images/suffix.png)
