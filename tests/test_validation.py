"""Tests for the rules in app/validation.py."""

from __future__ import annotations

import pytest

from app.models import Machine, Operation, Solution
from app.validation import validate_solution


def make_operation(**changes: object) -> Operation:
    """Return a valid operation. Use changes to replace some fields."""
    fields: dict[str, object] = {
        "jobId": "J1",
        "opId": "O1",
        "machineId": "M1",
        "start": 0,
        "end": 3,
        "duration": 3,
    }
    return Operation(**(fields | changes))


def make_solution(**changes: object) -> Solution:
    """Return a valid solution. Use changes to replace some fields."""
    fields: dict[str, object] = {
        "makespan": 5,
        "machines": [Machine(id="M1", name="Lathe"), Machine(id="M2", name="Drill")],
        "operations": [
            make_operation(),
            make_operation(opId="O2", machineId="M2", start=3, end=5, duration=2),
        ],
        "stats": {},
    }
    return Solution(**(fields | changes))


def test_accepts_a_valid_solution() -> None:
    validate_solution(make_solution())


def test_rejects_a_repeated_machine() -> None:
    machines = [Machine(id="M1", name="Lathe"), Machine(id="M1", name="Drill")]
    with pytest.raises(ValueError, match="Duplicate machine id"):
        validate_solution(make_solution(machines=machines))


def test_rejects_an_operation_that_ends_before_it_starts() -> None:
    operation = make_operation(start=4, end=2)
    with pytest.raises(ValueError, match="end must be >= start"):
        validate_solution(make_solution(operations=[operation]))


def test_rejects_an_unknown_machine() -> None:
    operation = make_operation(machineId="M9")
    with pytest.raises(ValueError, match="unknown machineId: M9"):
        validate_solution(make_solution(operations=[operation]))


def test_rejects_a_repeated_operation() -> None:
    operations = [make_operation(), make_operation()]
    with pytest.raises(ValueError, match="Duplicate operation id"):
        validate_solution(make_solution(operations=operations))


def test_rejects_a_makespan_before_the_last_operation_ends() -> None:
    with pytest.raises(ValueError, match="makespan must be"):
        validate_solution(make_solution(makespan=4))
