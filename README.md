# django-compact-uuid

[![Tests](https://github.com/ArchiveBox/django-compact-uuid/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-compact-uuid/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

🔑 Generate **UUIDv7** primary keys for Django models and display them as 32 hexadecimal digits without hyphens. UUIDv7 puts the timestamp first, so IDs sort by time and still work with Django’s `UUIDField`.

![Generating a UUIDv7 and checking its version in the Django shell](https://raw.githubusercontent.com/ArchiveBox/django-compact-uuid/main/docs/images/uuid7.png)

- **[UUIDv7 · RFC 9562 §5.7](https://www.rfc-editor.org/rfc/rfc9562.html#section-5.7)** stores Unix time in milliseconds in the first 48 bits of a 128-bit UUID.
- **[ULID specification](https://github.com/ulid/spec)** describes an alternative time-sortable identifier with a shorter, 26-character Base32 representation.

1. **Install**

   ```sh
   uv add git+https://github.com/ArchiveBox/django-compact-uuid.git
   ```

2. **`models.py`**

   ```python
   from django.db import models
   from django_compact_uuid import CompactUUIDField, uuid7


   class Invoice(models.Model):
       id = CompactUUIDField(primary_key=True, default=uuid7, editable=False)
   ```

- **Python 3.14+** · `uuid7()` uses [Python’s RFC 9562 generator](https://docs.python.org/3.14/library/uuid.html#uuid.uuid7).
- **Python 3.11–3.13** · [uuid7](https://pypi.org/project/uuid7/) uses an earlier draft timestamp layout. IDs from the two generators can sort out of chronological order when mixed.
- `compact_uuid(value)` accepts a UUID or a string with or without hyphens.
- Django records `CompactUUIDField` as its built-in `UUIDField` in migrations.

```mermaid
flowchart LR
    A["uuid7() · UUIDv7"] --> B["CompactUUID"]
    B -->|str| C["32 hex digits"]
    B -->|UUIDField| D["Database UUID"]
```

![A UUID displayed with and without hyphens compares equal](https://raw.githubusercontent.com/ArchiveBox/django-compact-uuid/main/docs/images/home.png)

On SQLite and PostgreSQL, importing the package adds the `__suffix` lookup to all Django UUID fields. It matches the final 12 hexadecimal digits. Multiple records can share a suffix.

```python
Invoice.objects.filter(id__suffix=suffix)
```

![Finding Home at /home/ from the last 12 digits of its translation key](https://raw.githubusercontent.com/ArchiveBox/django-compact-uuid/main/docs/images/suffix.png)

[Django UUIDField](https://docs.djangoproject.com/en/5.2/ref/models/fields/#uuidfield) · uuid7 ([PyPI](https://pypi.org/project/uuid7/), [GitHub](https://github.com/stevesimmons/uuid7))

## API Reference

[`__suffix`](#__suffix) · [`compact_uuid`](#compact_uuid) · [`CompactUUIDField`](#compactuuidfield) · [`uuid7`](#uuid7)

### `__suffix`

Use `Invoice.objects.filter(id__suffix=suffix)` when someone gives you only the last 12
hexadecimal digits of an invoice ID. Importing `django_compact_uuid` registers the
[lookup](https://github.com/ArchiveBox/django-compact-uuid/blob/main/django_compact_uuid/__init__.py) on all Django UUID fields in the current process.
SQLite and PostgreSQL compare the final digits of the stored UUID. The query can return
multiple invoices because two IDs can share a suffix.

### `compact_uuid`

[`from django_compact_uuid import compact_uuid`](https://github.com/ArchiveBox/django-compact-uuid/blob/main/django_compact_uuid/__init__.py#L38)

Use when reading a UUID from text or converting an existing UUID.

Returns a `CompactUUID` that prints without hyphens. Accepts hyphenated or compact text and preserves
`None`.

`compact_uuid(value: uuid.UUID | str | None) -> CompactUUID | None`

### `CompactUUIDField`

[`from django_compact_uuid import CompactUUIDField`](https://github.com/ArchiveBox/django-compact-uuid/blob/main/django_compact_uuid/__init__.py#L55)

Declare this field on a Django model to read UUIDs as `CompactUUID` values.

They print as 32 lowercase hexadecimal digits without hyphens. Migrations use Django’s built-in
`UUIDField`. Use `__suffix` to search by the final 12 digits on SQLite or PostgreSQL.

### `uuid7`

[`from django_compact_uuid import uuid7`](https://github.com/ArchiveBox/django-compact-uuid/blob/main/django_compact_uuid/__init__.py#L91)

Generate a time-ordered UUIDv7.

Use `default=uuid7` on a model field so Django generates a fresh ID for each new instance. Python 3.14
and later use RFC 9562. Earlier versions use a draft timestamp layout.

`uuid7() -> CompactUUID`
