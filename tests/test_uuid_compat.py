from uuid import UUID, uuid4

import pytest
from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.db import models

from django_compact_uuid import CompactUUID, CompactUUIDField, compact_uuid, uuid7


def test_compact_uuid():
    value = uuid4()
    compact = compact_uuid(value)
    assert isinstance(compact, CompactUUID)
    assert str(compact) == value.hex
    assert compact_uuid(str(value)) == compact_uuid(value.hex) == value
    assert compact_uuid(compact) is compact
    assert compact_uuid(None) is None


def test_uuid7():
    value = uuid7()
    assert isinstance(value, CompactUUID)
    assert UUID(str(value)).version == 7
    assert str(value) == value.hex


def test_compact_uuid_field():
    field = CompactUUIDField(default=uuid7, editable=False)
    value = field.get_default()
    assert field.to_python(value) is value
    assert field.to_python(None) is None
    assert field.to_python(str(value)) == value
    assert field.deconstruct() == models.UUIDField(default=uuid7, editable=False).deconstruct()
    with pytest.raises(ValidationError):
        field.to_python(str(value)[:-1])


@pytest.mark.django_db
@pytest.mark.parametrize("field", [CompactUUIDField(), models.UUIDField()])
def test_uuid_suffix(field):
    # Annotating a real permission exercises both backends' field conversions
    # and suffix SQL without introducing an application model or a migration.
    token = uuid7()
    permissions = Permission.objects.filter(codename="view_user").annotate(token=models.Value(token, output_field=field))
    permission = permissions.get(token__suffix=token.hex[-12:])
    assert permission.token == token
    if isinstance(field, CompactUUIDField):
        assert isinstance(permission.token, CompactUUID)
        assert str(permission.token) == token.hex
    assert not permissions.filter(token__suffix=token.hex[-11:]).exists()
