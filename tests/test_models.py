"""Unit tests for core model behavior."""

import pytest

from models import Project, Task, User


@pytest.fixture(autouse=True)
def resetCounters() -> None:
    """Reset model counters between tests to keep ids deterministic."""
    User.idCounter = 1
    Project.idCounter = 1
    Task.idCounter = 1


def testUserCreationAndSerialization() -> None:
    """Users should serialize and deserialize without losing fields."""
    user = User(name="Alex", email="alex@example.com")
    payload = user.toDict()

    rebuilt = User.fromDict(payload)
    assert rebuilt.id == 1
    assert rebuilt.name == "Alex"
    assert rebuilt.email == "alex@example.com"


def testProjectAddTaskRelationship() -> None:
    """Projects should track added task ids."""
    project = Project(title="CLI", description="Build it", dueDate="2026-12-01", userId=1)
    project.addTask(7)
    project.addTask(7)
    assert project.tasks == [7]


def testTaskStatusValidation() -> None:
    """Task status property should reject unknown values."""
    task = Task(title="Write tests", projectId=1)
    with pytest.raises(ValueError):
        task.status = "done"


def testTaskMarkCompleted() -> None:
    """mark_completed should set completed status."""
    task = Task(title="Ship", projectId=1)
    task.markCompleted()
    assert task.status == "completed"
