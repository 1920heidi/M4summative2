"""Project model."""


class Project:
    """Represents a project owned by a user and containing tasks."""

    idCounter = 1

    def __init__(
        self,
        title: str,
        description: str,
        dueDate: str,
        userId: int,
        projectId: int | None = None,
        tasks: list[int] | None = None,
    ):
        """Initialize a project with ownership and metadata."""
        self.id = projectId if projectId is not None else Project.idCounter
        self.title = title
        self.description = description
        self.dueDate = dueDate
        self.userId = userId
        self.tasks = tasks or []
        if projectId is None:
            Project.idCounter += 1

    @property
    def title(self) -> str:
        """Return the project title."""
        return self.titleValue

    @title.setter
    def title(self, value: str) -> None:
        """Validate and set the project title."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Project title must be a non-empty string")
        self.titleValue = value.strip()

    @property
    def description(self) -> str:
        """Return the project description."""
        return self.descriptionValue

    @description.setter
    def description(self, value: str) -> None:
        """Set a normalized project description."""
        if value is None:
            value = ""
        if not isinstance(value, str):
            raise ValueError("Project description must be a string")
        self.descriptionValue = value.strip()

    @property
    def dueDate(self) -> str:
        """Return the due date text."""
        return self.dueDateValue

    @dueDate.setter
    def dueDate(self, value: str) -> None:
        """Set due date as a string for lightweight persistence."""
        if value is None:
            value = ""
        if not isinstance(value, str):
            raise ValueError("Due date must be a string")
        self.dueDateValue = value.strip()

    @property
    def tasks(self) -> list[int]:
        """Return task ids linked to this project."""
        return self.tasksList

    @tasks.setter
    def tasks(self, value: list[int]) -> None:
        """Validate and set linked task ids."""
        if not isinstance(value, list):
            raise ValueError("Tasks must be a list of ids")
        self.tasksList = value

    def addTask(self, taskId: int) -> None:
        """Attach a task id if it is not already linked."""
        if taskId not in self.tasks:
            self.tasks.append(taskId)

    def toDict(self) -> dict:
        """Serialize this project to a dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "dueDate": self.dueDate,
            "userId": self.userId,
            "tasks": self.tasks,
        }

    @classmethod
    def fromDict(cls, payload: dict) -> "Project":
        """Create a project object from dictionary data."""
        return cls(
            title=payload["title"],
            description=payload.get("description", ""),
            dueDate=payload.get("dueDate", ""),
            userId=payload.get("userId"),
            projectId=payload["id"],
            tasks=payload.get("tasks", []),
        )

    @classmethod
    def syncCounter(cls, projects: list["Project"]) -> None:
        """Move the class id counter to the next available value."""
        maxId = max((project.id for project in projects), default=0)
        cls.idCounter = maxId + 1

    def __str__(self) -> str:
        """Return a readable project summary for CLI output."""
        return f"Project(id={self.id}, title={self.title}, due date={self.dueDate or 'N/A'}, tasks={len(self.tasks)})"
