"""Base person model used for inheritance."""


class Person:
    """Represents common person fields shared by user-like entities."""

    def __init__(self, name: str, email: str):
        """Initialize a person with validated name and email."""
        self.name = name
        self.email = email

    @property
    def name(self) -> str:
        """Return the person's name."""
        return self.nameValue

    @name.setter
    def name(self, value: str) -> None:
        """Validate and set the person's name."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Name must be a non-empty string")
        self.nameValue = value.strip()

    @property
    def email(self) -> str:
        """Return the person's email."""
        return self.emailValue

    @email.setter
    def email(self, value: str) -> None:
        """Validate and set the person's email."""
        if not isinstance(value, str) or "@" not in value:
            raise ValueError("Email must contain '@'")
        self.emailValue = value.strip().lower()

    def __repr__(self) -> str:
        """Return a developer-friendly representation."""
        return f"Person(name={self.name!r}, email={self.email!r})"
