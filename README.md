# django-compact-uuid

[![Tests](https://github.com/ArchiveBox/django-compact-uuid/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-compact-uuid/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

🔑 **Give Django records compact [UUIDv7](https://www.rfc-editor.org/rfc/rfc9562.html#section-5.7) identifiers that sort by creation time.**

- Generate IDs before saving records.
- Accept standard UUIDs and display them without hyphens.
- Look up records by the last 12 characters of an ID.

![Generating a UUIDv7 and checking its version in the Django shell](https://raw.githubusercontent.com/ArchiveBox/django-compact-uuid/main/docs/images/uuid7.png)

- **[UUIDv7 · RFC 9562 §5.7](https://www.rfc-editor.org/rfc/rfc9562.html#section-5.7)** stores Unix time in milliseconds in the first 48 bits of a 128-bit UUID.
- **[ULID specification](https://github.com/ulid/spec)** describes an alternative time-sortable identifier with a shorter, 26-character Base32 representation.

1. **Install**

   ```sh
   uv add django-compact-uuid
   ```

2. **`models.py`**

   ```python
   from django.db import models
   from django_compact_uuid import CompactUUIDField, uuid7


   class Invoice(models.Model):
       id = CompactUUIDField(primary_key=True, default=uuid7, editable=False)
   ```

3. **Django shell** · after migrating the model, check the reference before saving

   ```python
   from uuid import UUID
   from django_compact_uuid import compact_uuid

   invoice = Invoice()
   reference = str(invoice.pk)
   assert len(reference) == 32
   assert compact_uuid(str(UUID(reference))) == invoice.pk
   invoice.save()
   ```

```mermaid
flowchart LR
    A["uuid7() · UUIDv7"] --> B["CompactUUID"]
    B -->|str| C["32 hex digits"]
    B -->|UUIDField| D["Database UUID"]
```

![A UUID displayed with and without hyphens compares equal](https://raw.githubusercontent.com/ArchiveBox/django-compact-uuid/main/docs/images/home.png)

On SQLite and PostgreSQL, `__suffix` finds records by the last 12 characters of a UUID.

```python
short_reference = reference[-12:]
matches = Invoice.objects.filter(id__suffix=short_reference)
```

![Finding Home at /home/ from the last 12 digits of its translation key](https://raw.githubusercontent.com/ArchiveBox/django-compact-uuid/main/docs/images/suffix.png)

[ArchiveBox models](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/base_models/models.py) · [Django UUIDField](https://docs.djangoproject.com/en/5.2/ref/models/fields/#uuidfield) · uuid7 ([PyPI](https://pypi.org/project/uuid7/), [GitHub](https://github.com/stevesimmons/uuid7))

## API Reference

[`__suffix`](#__suffix) · [`CompactUUID`](#compactuuid) · [`compact_uuid`](#compact_uuid) · [`CompactUUIDField`](#compactuuidfield) · [`uuid7`](#uuid7)

### `__suffix`

Importing `django_compact_uuid` registers [`__suffix`](https://github.com/ArchiveBox/django-compact-uuid/blob/main/django_compact_uuid/__init__.py) on Django UUID fields. Use it in a filter or select just the short reference for a report.

```python
Invoice.objects.values_list("id__suffix", flat=True)
```

### `CompactUUID`

[`from django_compact_uuid import CompactUUID`](https://github.com/ArchiveBox/django-compact-uuid/blob/main/django_compact_uuid/__init__.py#L23)

```python
class CompactUUID(uuid.UUID): ...
```

A UUID that prints as 32 lowercase hexadecimal digits. Use [`compact_uuid()`](#compact_uuid) to convert text or an existing UUID.

### `compact_uuid`

[`from django_compact_uuid import compact_uuid`](https://github.com/ArchiveBox/django-compact-uuid/blob/main/django_compact_uuid/__init__.py#L38)

```python
@overload
def compact_uuid(value: uuid.UUID | str) -> CompactUUID: ...
@overload
def compact_uuid(value: None) -> None: ...
def compact_uuid(value: uuid.UUID | str | None) -> CompactUUID | None: ...
```

Use when reading a UUID from text or converting an existing UUID.

Returns a [`CompactUUID`](#compactuuid) that prints without hyphens. Accepts hyphenated or compact text and preserves
`None`.

### `CompactUUIDField`

[`from django_compact_uuid import CompactUUIDField`](https://github.com/ArchiveBox/django-compact-uuid/blob/main/django_compact_uuid/__init__.py#L55)

```python
class CompactUUIDField(models.UUIDField):
    def to_python(self, value): ...

    def from_db_value(self, value, expression, connection): ...

    def deconstruct(self): ...
```

Declare this field on a Django model to read UUIDs as [`CompactUUID`](#compactuuid) values.

They print as 32 lowercase hexadecimal digits without hyphens. Migrations use Django’s built-in
`UUIDField`. Use `__suffix` to search by the final 12 digits on SQLite or PostgreSQL.

### `uuid7`

[`from django_compact_uuid import uuid7`](https://github.com/ArchiveBox/django-compact-uuid/blob/main/django_compact_uuid/__init__.py#L91)

```python
def uuid7() -> CompactUUID: ...
```

Use `default=uuid7` to generate a fresh value for each new model instance.

- **Python 3.14+** · [`uuid.uuid7()`](https://docs.python.org/3.14/library/uuid.html#uuid.uuid7) follows [RFC 9562 §5.7](https://www.rfc-editor.org/rfc/rfc9562.html#section-5.7).
- **Python 3.11–3.13** · [uuid7](https://pypi.org/project/uuid7/) uses the earlier draft timestamp layout.
- **Records from both layouts** · order by a shared creation date field for chronological reports.
