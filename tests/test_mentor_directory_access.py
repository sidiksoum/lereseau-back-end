from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.api.routes.v1.users import get_premium_certified_mentors
from app.models.user import RoleEnum, RoleTypeEnum


class EmptyQuery:
    def filter(self, *args):
        return self

    def all(self):
        return []


class EmptyDatabase:
    def query(self, model):
        return EmptyQuery()


def make_user(role_type, *, is_premium=False, is_certified=False):
    return SimpleNamespace(
        role=RoleEnum.USER,
        roleType=role_type,
        isPremium=is_premium,
        nineaUploaded=is_certified,
        id="current-user",
    )


def test_certified_professional_can_access_mentor_directory():
    result = get_premium_certified_mentors(
        db=EmptyDatabase(),
        current_user=make_user(RoleTypeEnum.professional, is_certified=True),
    )

    assert result == []


def test_premium_student_can_access_mentor_directory():
    result = get_premium_certified_mentors(
        db=EmptyDatabase(),
        current_user=make_user(RoleTypeEnum.student, is_premium=True),
    )

    assert result == []


def test_nonpremium_student_cannot_access_mentor_directory():
    with pytest.raises(HTTPException) as error:
        get_premium_certified_mentors(
            db=EmptyDatabase(),
            current_user=make_user(RoleTypeEnum.student),
        )

    assert error.value.status_code == 403
