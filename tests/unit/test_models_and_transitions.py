"""Testes de unidade para modelos de domínio e regras de transição."""

import pytest

from taskflow.config import Settings
from taskflow.models import PRIORITY_WEIGHTS, TaskPriority, TaskStatus, is_valid_transition


@pytest.mark.parametrize(
    ("current", "target", "expected"),
    [
        (TaskStatus.TODO, TaskStatus.IN_PROGRESS, True),
        (TaskStatus.TODO, TaskStatus.DONE, False),
        (TaskStatus.IN_PROGRESS, TaskStatus.REVIEW, True),
        (TaskStatus.IN_PROGRESS, TaskStatus.DONE, True),
        (TaskStatus.REVIEW, TaskStatus.DONE, True),
        (TaskStatus.DONE, TaskStatus.TODO, False),
        (TaskStatus.DONE, TaskStatus.IN_PROGRESS, True),
        (TaskStatus.TODO, TaskStatus.TODO, True),
    ],
)
def test_task_status_transitions(current: TaskStatus, target: TaskStatus, expected: bool) -> None:
    assert is_valid_transition(current, target) is expected


def test_priority_weights_ordering() -> None:
    assert PRIORITY_WEIGHTS[TaskPriority.LOW] < PRIORITY_WEIGHTS[TaskPriority.MEDIUM]
    assert PRIORITY_WEIGHTS[TaskPriority.MEDIUM] < PRIORITY_WEIGHTS[TaskPriority.HIGH]
    assert PRIORITY_WEIGHTS[TaskPriority.HIGH] < PRIORITY_WEIGHTS[TaskPriority.CRITICAL]


def test_settings_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TASKFLOW_ENV", "staging")
    monkeypatch.setenv("TASKFLOW_PORT", "9090")
    cfg = Settings.from_env()
    assert cfg.environment == "staging"
    assert cfg.port == 9090
