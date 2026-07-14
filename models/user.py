"""User model."""

from .person import Person


class User(Person):
    """Represents a user who can own one or more projects."""

    idCounter = 1

    def __init__(self, name: str, email: str, userId: int | None = None, projects: list[int] | None = None):
        """Initialize a user with an id and optional project references."""
        super().__init__(name, email)
        self.id = userId if userId is not None else User.idCounter
        self.projects = projects or []
        if userId is None:
            User.idCounter += 1

    @property
    def projects(self) -> list[int]:
        """Return project ids owned by this user."""
        return self.projectsList

    @projects.setter
    def projects(self, value: list[int]) -> None:
        """Validate and set project id references."""
        if not isinstance(value, list):
            raise ValueError("Projects must be a list of ids")
        self.projectsList = value

    def addProject(self, projectId: int) -> None:
        """Attach a project id to this user if it is not already linked."""
        if projectId not in self.projects:
            self.projects.append(projectId)

    def toDict(self) -> dict:
        """Serialize this user to a plain dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "projects": self.projects,
        }

    @classmethod
    def fromDict(cls, payload: dict) -> "User":
        """Create a user object from dictionary data."""
        return cls(
            name=payload["name"],
            email=payload["email"],
            userId=payload["id"],
            projects=payload.get("projects", []),
        )

    @classmethod
    def syncCounter(cls, users: list["User"]) -> None:
        """Move the class id counter to the next available value."""
        maxId = max((user.id for user in users), default=0)
        cls.idCounter = maxId + 1

    def __str__(self) -> str:
        """Return a readable user summary for CLI output."""
        return f"User(id={self.id}, name={self.name}, email={self.email}, projects={len(self.projects)})"
