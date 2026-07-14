"""Task model."""


class Task:
    """Represents a task belonging to one project."""

    idCounter = 1
    ALLOWED_STATUSES = {"pending", "in-progress", "completed"}

    def __init__(
        self,
        title: str,
        projectId: int,
        assignedTo: str = "",
        status: str = "pending",
        taskId: int | None = None,
    ):
        """Initialize a task with ownership, assignee, and workflow status."""
        self.id = taskId if taskId is not None else Task.idCounter
        self.title = title
        self.projectId = projectId
        self.assignedTo = assignedTo
        self.status = status
        if taskId is None:
            Task.idCounter += 1

    @property
    def title(self) -> str:
        """Return the task title."""
        return self.titleValue

    @title.setter
    def title(self, value: str) -> None:
        """Validate and set the task title."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Task title must be a non-empty string")
        self.titleValue = value.strip()

    @property
    def assignedTo(self) -> str:
        """Return assignee display text."""
        return self.assignedToValue

    @assignedTo.setter
    def assignedTo(self, value: str) -> None:
        """Set assignee text for this task."""
        if value is None:
            value = ""
        if not isinstance(value, str):
            raise ValueError("Assigned-to must be a string")
        self.assignedToValue = value.strip()

    @property
    def status(self) -> str:
        """Return workflow status for this task."""
        return self.statusValue

    @status.setter
    def status(self, value: str) -> None:
        """Validate and set a supported workflow status."""
        if not isinstance(value, str):
            raise ValueError("Task status must be a string")
        normalized = value.strip().lower()
        if normalized not in Task.ALLOWED_STATUSES:
            allowed = ", ".join(sorted(Task.ALLOWED_STATUSES))
            raise ValueError(f"Invalid status. Use one of: {allowed}")
        self.statusValue = normalized

    def markCompleted(self) -> None:
        """Set this task status to completed."""
        self.status = "completed"

    def toDict(self) -> dict:
        """Serialize this task to a dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "projectId": self.projectId,
            "assignedTo": self.assignedTo,
            "status": self.status,
        }

    @classmethod
    def fromDict(cls, payload: dict) -> "Task":
        """Create a task object from dictionary data."""
        return cls(
            title=payload["title"],
            projectId=payload.get("projectId"),
            assignedTo=payload.get("assignedTo", ""),
            status=payload.get("status", "pending"),
            taskId=payload["id"],
        )

    @classmethod
    def syncCounter(cls, tasks: list["Task"]) -> None:
        """Move the class id counter to the next available value."""
        maxId = max((task.id for task in tasks), default=0)
        cls.idCounter = maxId + 1

    def __str__(self) -> str:
        """Return a readable task summary for CLI output."""
        assignee = self.assignedTo or "unassigned"
        return f"Task(id={self.id}, title={self.title}, status={self.status}, assigned to={assignee})"
