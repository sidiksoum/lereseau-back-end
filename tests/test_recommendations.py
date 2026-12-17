from types import SimpleNamespace

from app.services.recommendations import (
    profile_completion,
    score_profile_match_percent,
)


def test_profile_completion_reaches_100_for_complete_profile():
    user = SimpleNamespace(
        roleType="student",
        avatarUrl="https://example.com/avatar.png",
        firstName="Awa",
        lastName="Diop",
        location="Dakar",
        about="Étudiante en intelligence artificielle",
        educationLevel="Master 2",
        studyDomain="Intelligence artificielle",
        skills=["Python", "Machine Learning"],
        experiences=[SimpleNamespace(title="Stage Data")],
        educations=[SimpleNamespace(degree="Master")],
    )

    result = profile_completion(user)

    assert result["percentage"] == 100
    assert result["complete"] is True


def test_mentor_match_can_reach_premium_threshold():
    student = SimpleNamespace(
        roleType="student",
        skills=["Python", "Data Science"],
        studyDomain="Intelligence artificielle",
        workDomain=None,
        jobTitle=None,
    )
    mentor = SimpleNamespace(
        roleType="professional",
        skills=["Python", "Data Science"],
        studyDomain=None,
        workDomain="Intelligence artificielle",
        jobTitle="Data Scientist",
        experiences=[SimpleNamespace(title="Data Scientist", company=None, description="Python")],
    )

    score = score_profile_match_percent(student, mentor)

    assert score >= 85
