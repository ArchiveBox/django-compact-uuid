# django-compact-uuid

[![Tests](https://github.com/ArchiveBox/django-compact-uuid/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-compact-uuid/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

🔑 Display Django UUIDs as 32 hexadecimal digits without hyphens. The database still stores the same identifier.

Use `value.hex` for a single string. `CompactUUIDField` applies the format automatically whenever a model’s UUID appears in a URL, template or log.

![Comparing the Wagtail home page’s translation key with its compact form](docs/images/home.png)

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

- `uuid7()` generates a UUID that starts with the creation time.
- `compact_uuid(value)` accepts a UUID or a string with or without hyphens.
- Django records `CompactUUIDField` as its built-in `UUIDField` in migrations.

```mermaid
flowchart LR
    A["uuid7()"] --> B["CompactUUID"]
    B -->|str| C["32 hex digits"]
    B -->|UUIDField| D["Database UUID"]
```

![Generating a UUID and checking its version in the Django shell](docs/images/uuid7.png)

On SQLite and PostgreSQL, importing the package adds the `__suffix` lookup to all Django UUID fields. It matches the final 12 hexadecimal digits. Multiple records can share a suffix.

```python
Invoice.objects.filter(id__suffix=suffix)
```

![Finding Home at /home/ from the last 12 digits of its translation key](docs/images/suffix.png)

[Django UUIDField](https://docs.djangoproject.com/en/5.2/ref/models/fields/#uuidfield) · [ArchiveBox models](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/base_models/models.py) · uuid7 for Python < 3.14 ([PyPI](https://pypi.org/project/uuid7/), [GitHub](https://github.com/stevesimmons/uuid7))
