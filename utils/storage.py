"""JSON-backed persistence for users, projects, and tasks."""

from __future__ import annotations

import json
from pathlib import Path

from models import Project, Task, User


class DataStore:
    """Manages loading, querying, and saving domain data."""

    def __init__(self, dataDir: str = "data"):
        """Initialize file paths and ensure backing JSON files exist."""
        self.dataDir = Path(dataDir)
        self.usersFile = self.dataDir / "users.json"
        self.projectsFile = self.dataDir / "projects.json"
        self.tasksFile = self.dataDir / "tasks.json"
        self.ensureFiles()

    def ensureFiles(self) -> None:
        """Create data directory and empty JSON files when missing."""
        self.dataDir.mkdir(parents=True, exist_ok=True)
        for filePath in (self.usersFile, self.projectsFile, self.tasksFile):
            if not filePath.exists():
                filePath.write_text("[]", encoding="utf-8")

    def readJson(self, filePath: Path) -> list[dict]:
        """Read a JSON array from disk with malformed-file fallback."""
        try:
            with filePath.open("r", encoding="utf-8") as source:
                payload = json.load(source)
            if not isinstance(payload, list):
                return []
            return payload
        except FileNotFoundError:
            return []
        except json.JSONDecodeError:
            return []

    def writeJson(self, filePath: Path, records: list[dict]) -> None:
        """Persist a JSON array to disk with pretty formatting."""
        try:
            with filePath.open("w", encoding="utf-8") as target:
                json.dump(records, target, indent=2)
        except OSError as exc:
            raise RuntimeError(f"Failed writing {filePath.name}: {exc}") from exc

    def loadUsers(self) -> list[User]:
        """Load and deserialize all users."""
        users = [User.fromDict(record) for record in self.readJson(self.usersFile)]
        User.syncCounter(users)
        return users

    def saveUsers(self, users: list[User]) -> None:
        """Serialize and save all user objects."""
        self.writeJson(self.usersFile, [user.toDict() for user in users])

    def loadProjects(self) -> list[Project]:
        """Load and deserialize all projects."""
        projects = [Project.fromDict(record) for record in self.readJson(self.projectsFile)]
        Project.syncCounter(projects)
        return projects

    def saveProjects(self, projects: list[Project]) -> None:
        """Serialize and save all project objects."""
        self.writeJson(self.projectsFile, [project.toDict() for project in projects])

    def loadTasks(self) -> list[Task]:
        """Load and deserialize all tasks."""
        tasks = [Task.fromDict(record) for record in self.readJson(self.tasksFile)]
        Task.syncCounter(tasks)
        return tasks

    def saveTasks(self, tasks: list[Task]) -> None:
        """Serialize and save all task objects."""
        self.writeJson(self.tasksFile, [task.toDict() for task in tasks])

    def findUserByName(self, name: str) -> User | None:
        """Return the first user matching name, case-insensitive."""
        normalized = name.strip().lower()
        for user in self.loadUsers():
            if user.name.lower() == normalized:
                return user
        return None

    def findProjectByTitle(self, title: str) -> Project | None:
        """Return the first project matching title, case-insensitive."""
        normalized = title.strip().lower()
        for project in self.loadProjects():
            if project.title.lower() == normalized:
                return project
        return None

    def addUser(self, name: str, email: str) -> User:
        """Create and persist a new user."""
        users = self.loadUsers()
        if any(user.email == email.strip().lower() for user in users):
            raise ValueError("A user with this email already exists")
        user = User(name=name, email=email)
        users.append(user)
        self.saveUsers(users)
        return user

    def listUsers(self) -> list[User]:
        """Return all users."""
        return self.loadUsers()

    def addProject(self, userName: str, title: str, description: str, dueDate: str) -> Project:
        """Create and persist a project tied to an existing user."""
        users = self.loadUsers()
        user = next((item for item in users if item.name.lower() == userName.strip().lower()), None)
        if not user:
            raise ValueError(f"User '{userName}' was not found")

        projects = self.loadProjects()
        if any(project.title.lower() == title.strip().lower() for project in projects):
            raise ValueError("A project with this title already exists")

        project = Project(
            title=title,
            description=description,
            dueDate=dueDate,
            userId=user.id,
        )
        projects.append(project)
        user.addProject(project.id)

        self.saveProjects(projects)
        self.saveUsers(users)
        return project

    def listProjects(self, userName: str | None = None) -> list[Project]:
        """Return all projects or projects filtered by owner name."""
        projects = self.loadProjects()
        if not userName:
            return projects

        user = self.findUserByName(userName)
        if not user:
            raise ValueError(f"User '{userName}' was not found")

        return [project for project in projects if project.userId == user.id]

    def addTask(self, projectTitle: str, title: str, assignedTo: str = "", status: str = "pending") -> Task:
        """Create and persist a task tied to an existing project."""
        projects = self.loadProjects()
        project = next((item for item in projects if item.title.lower() == projectTitle.strip().lower()), None)
        if not project:
            raise ValueError(f"Project '{projectTitle}' was not found")

        tasks = self.loadTasks()
        task = Task(title=title, projectId=project.id, assignedTo=assignedTo, status=status)
        tasks.append(task)
        project.addTask(task.id)

        self.saveTasks(tasks)
        self.saveProjects(projects)
        return task

    def listTasks(self, projectTitle: str | None = None) -> list[Task]:
        """Return all tasks or tasks filtered by project title."""
        tasks = self.loadTasks()
        if not projectTitle:
            return tasks

        project = self.findProjectByTitle(projectTitle)
        if not project:
            raise ValueError(f"Project '{projectTitle}' was not found")

        return [task for task in tasks if task.projectId == project.id]

    def updateTaskStatus(self, taskId: int, status: str) -> Task:
        """Update and persist a task's workflow status."""
        tasks = self.loadTasks()
        task = next((item for item in tasks if item.id == taskId), None)
        if not task:
            raise ValueError(f"Task id '{taskId}' was not found")

        task.status = status
        self.saveTasks(tasks)
        return task

    def completeTask(self, taskId: int) -> Task:
        """Mark an existing task as completed."""
        return self.updateTaskStatus(taskId=taskId, status="completed")
