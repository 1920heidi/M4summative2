"""CLI entry point for the project management tool."""

from __future__ import annotations

import argparse
from pathlib import Path

from rich.console import Console
from rich.table import Table

from utils.storage import DataStore

console = Console()


def renderUsers(store: DataStore) -> None:
    """Render all users in a table."""
    users = store.listUsers()
    if not users:
        console.print("No users found.", style="yellow")
        return

    table = Table(title="Users")
    table.add_column("ID", justify="right")
    table.add_column("Name")
    table.add_column("Email")
    table.add_column("Projects", justify="right")

    for user in users:
        table.add_row(str(user.id), user.name, user.email, str(len(user.projects)))
    console.print(table)


def renderProjects(store: DataStore, userName: str | None = None) -> None:
    """Render all projects, optionally filtered by owner name."""
    projects = store.listProjects(userName=userName)
    if not projects:
        console.print("No projects found.", style="yellow")
        return

    table = Table(title="Projects")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Owner ID", justify="right")
    table.add_column("Due Date")
    table.add_column("Tasks", justify="right")

    for project in projects:
        table.add_row(
            str(project.id),
            project.title,
            str(project.userId),
            project.dueDate or "N/A",
            str(len(project.tasks)),
        )
    console.print(table)


def renderTasks(store: DataStore, projectTitle: str | None = None) -> None:
    """Render all tasks, optionally filtered by project title."""
    tasks = store.listTasks(projectTitle=projectTitle)
    if not tasks:
        console.print("No tasks found.", style="yellow")
        return

    table = Table(title="Tasks")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Project ID", justify="right")
    table.add_column("Assigned To")
    table.add_column("Status")

    for task in tasks:
        table.add_row(
            str(task.id),
            task.title,
            str(task.projectId),
            task.assignedTo or "unassigned",
            task.status,
        )
    console.print(table)


def buildParser() -> argparse.ArgumentParser:
    """Create and return the top-level CLI parser."""
    parser = argparse.ArgumentParser(description="Project Management CLI")
    parser.add_argument(
        "--data-dir",
        dest="dataDir",
        default=str(Path(__file__).parent / "data"),
        help="Directory holding users.json, projects.json, and tasks.json",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    addUser = subparsers.add_parser("add-user", help="Add a user")
    addUser.add_argument("--name", required=True, help="User name")
    addUser.add_argument("--email", required=True, help="User email")

    subparsers.add_parser("list-users", help="List all users")

    addProject = subparsers.add_parser("add-project", help="Add a project")
    addProject.add_argument("--user", required=True, help="Owner user name")
    addProject.add_argument("--title", required=True, help="Project title")
    addProject.add_argument("--description", default="", help="Project description")
    addProject.add_argument("--due-date", dest="dueDate", default="", help="Project due date text")

    listProjects = subparsers.add_parser("list-projects", help="List projects")
    listProjects.add_argument("--user", help="Filter by owner user name")

    addTask = subparsers.add_parser("add-task", help="Add a task")
    addTask.add_argument("--project", required=True, help="Project title")
    addTask.add_argument("--title", required=True, help="Task title")
    addTask.add_argument("--assigned-to", dest="assignedTo", default="", help="Task assignee")
    addTask.add_argument(
        "--status",
        default="pending",
        choices=["pending", "in-progress", "completed"],
        help="Initial status",
    )

    listTasks = subparsers.add_parser("list-tasks", help="List tasks")
    listTasks.add_argument("--project", help="Filter by project title")

    updateTask = subparsers.add_parser("update-task", help="Update task status")
    updateTask.add_argument("--id", required=True, type=int, help="Task id")
    updateTask.add_argument(
        "--status",
        required=True,
        choices=["pending", "in-progress", "completed"],
        help="New status",
    )

    completeTask = subparsers.add_parser("complete-task", help="Mark task as completed")
    completeTask.add_argument("--id", required=True, type=int, help="Task id")

    return parser


def runCommand(args: argparse.Namespace, store: DataStore) -> int:
    """Execute one CLI command and return a process-like status code."""
    try:
        if args.command == "add-user":
            user = store.addUser(name=args.name, email=args.email)
            console.print(f"Added {user}", style="green")
        elif args.command == "list-users":
            renderUsers(store)
        elif args.command == "add-project":
            project = store.addProject(
                userName=args.user,
                title=args.title,
                description=args.description,
                dueDate=args.dueDate,
            )
            console.print(f"Added {project}", style="green")
        elif args.command == "list-projects":
            renderProjects(store, userName=args.user)
        elif args.command == "add-task":
            task = store.addTask(
                projectTitle=args.project,
                title=args.title,
                assignedTo=args.assignedTo,
                status=args.status,
            )
            console.print(f"Added {task}", style="green")
        elif args.command == "list-tasks":
            renderTasks(store, projectTitle=args.project)
        elif args.command == "update-task":
            task = store.updateTaskStatus(taskId=args.id, status=args.status)
            console.print(f"Updated {task}", style="green")
        elif args.command == "complete-task":
            task = store.completeTask(taskId=args.id)
            console.print(f"Completed {task}", style="green")
        else:
            console.print("Unknown command", style="red")
            return 2
        return 0
    except ValueError as exc:
        console.print(f"Error: {exc}", style="red")
        return 1
    except RuntimeError as exc:
        console.print(f"Storage error: {exc}", style="red")
        return 1


def main() -> int:
    """Parse CLI args and route execution to command handlers."""
    parser = buildParser()
    args = parser.parse_args()
    store = DataStore(dataDir=args.dataDir)
    return runCommand(args, store)


if __name__ == "__main__":
    raise SystemExit(main())
