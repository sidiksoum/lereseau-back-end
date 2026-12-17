from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.api.routes.v1.publishing import _require_certified_publisher
from app.models.user import RoleTypeEnum, StatusEnum


@pytest.mark.parametrize(
    "role_type",
    [RoleTypeEnum.professional, RoleTypeEnum.institution],
)
def test_certified_professional_and_institution_can_publish(role_type):
    user = SimpleNamespace(roleType=role_type, status=StatusEnum.VERIFIED)

    assert _require_certified_publisher(user) is user


@pytest.mark.parametrize(
    ("role_type", "status"),
    [
        (RoleTypeEnum.student, StatusEnum.VERIFIED),
        (RoleTypeEnum.professional, StatusEnum.PENDING),
        (RoleTypeEnum.institution, StatusEnum.PENDING),
    ],
)
def test_only_certified_professionals_and_institutions_can_publish(role_type, status):
    user = SimpleNamespace(roleType=role_type, status=status)

    with pytest.raises(HTTPException) as error:
        _require_certified_publisher(user)

    assert error.value.status_code == 403
