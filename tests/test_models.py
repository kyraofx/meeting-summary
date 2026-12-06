import pytest

from datetime import date
from pydantic import ValidationError

from models import ActionItem, Participant


def test_valid_action_item():

    action = ActionItem(
        task="Build prototype",
        owner="Alex",
        deadline="2026-12-07"
    )

    assert action.owner == "Alex"
    assert action.deadline == date(2026, 12, 7)


def test_invalid_deadline():

    with pytest.raises(ValidationError):

        ActionItem(
            task="Build prototype",
            owner="Alex",
            deadline="banana"
        )


def test_unknown_owner():

    action = ActionItem(
        task="Review project",
        owner=None,
        deadline=None
    )

    assert action.owner is None
    assert action.deadline is None


def test_missing_required_field():

    with pytest.raises(ValidationError):

        ActionItem(
            task="Review project",
            deadline=None
        )


def test_extra_field_rejected():

    with pytest.raises(ValidationError):

        Participant(
            name="Alex",
            role="Engineer",
            department="Technology"
        )