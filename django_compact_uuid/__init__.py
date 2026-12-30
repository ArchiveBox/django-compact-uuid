"""### `__suffix`

Use `Invoice.objects.filter(id__suffix=suffix)` when someone gives you only the last 12
hexadecimal digits of an invoice ID. Importing `django_compact_uuid` registers the
[lookup](django_compact_uuid/__init__.py) on all Django UUID fields in the current process.
SQLite and PostgreSQL compare the final digits of the stored UUID. The query can return
multiple invoices because two IDs can share a suffix.
"""

import sys
import uuid
from importlib import import_module
from typing import overload

from django.db import models

if sys.version_info >= (3, 14):
    _UUID7_GENERATOR = uuid.uuid7
else:
    _UUID7_GENERATOR = import_module("uuid_extensions").uuid7


class CompactUUID(uuid.UUID):
    # A Python UUID whose string form is 32 lowercase hexadecimal digits without hyphens.

    def __str__(self) -> str:
        return self.hex


@overload
def compact_uuid(value: uuid.UUID | str) -> CompactUUID: ...


@overload
def compact_uuid(value: None) -> None: ...


def compact_uuid(value: uuid.UUID | str | None) -> CompactUUID | None:
    """Use when reading a UUID from text or converting an existing UUID.

    Returns a `CompactUUID` that prints without hyphens. Accepts hyphenated or compact text and preserves
    `None`.
    """
    if value is None:
        return None
    if isinstance(value, CompactUUID):
        return value
    if isinstance(value, uuid.UUID):
        # ORM reads already decoded the UUID. Reuse its integer instead of
        # formatting and parsing hex again for every primary/foreign key.
        return CompactUUID(int=value.int)
    return CompactUUID(str(value))


class CompactUUIDField(models.UUIDField):
    """Declare this field on a Django model to read UUIDs as `CompactUUID` values.

    They print as 32 lowercase hexadecimal digits without hyphens. Migrations use Django’s built-in
    `UUIDField`. Use `__suffix` to search by the final 12 digits on SQLite or PostgreSQL.
    """

    def to_python(self, value):
        if value is None or isinstance(value, CompactUUID):
            return value
        return compact_uuid(super().to_python(value))

    def from_db_value(self, value, expression, connection):
        return self.to_python(value)

    def deconstruct(self):
        name, _path, args, kwargs = super().deconstruct()
        return name, "django.db.models.UUIDField", args, kwargs


@models.UUIDField.register_lookup
class UUIDSuffix(models.Transform):
    # Indexable 12-character suffix for both native and text UUID storage.

    lookup_name = "suffix"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, output_field=models.CharField(max_length=12), **kwargs)

    # Keep the length literal identical in the index and parameterized queries.
    template = "RIGHT(CAST(%(expressions)s AS TEXT), 12)"

    def as_sqlite(self, compiler, connection, **extra_context):
        return self.as_sql(compiler, connection, template="SUBSTR(CAST(%(expressions)s AS TEXT), -12)", **extra_context)


def uuid7() -> CompactUUID:
    """Generate a time-ordered UUIDv7.

    Use `default=uuid7` on a model field so Django generates a fresh ID for each new instance. Python 3.14
    and later use RFC 9562. Earlier versions use a draft timestamp layout.
    """
    value = compact_uuid(_UUID7_GENERATOR())
    assert value is not None
    return value


__all__ = ["CompactUUID", "CompactUUIDField", "compact_uuid", "uuid7"]
