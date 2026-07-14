"""Tests for CLI command routing and persistence behavior."""

from pathlib import Path

from main import buildParser, runCommand
from utils.storage import DataStore


def parseForTest(argv: list[str]):
    """Build parser and parse CLI args for test commands."""
    return buildParser().parse_args(argv)


def bootstrapStore(tmpPath: Path) -> tuple[DataStore, str]:
    """Create a throwaway datastore path for each test."""
    dataDir = tmpPath / "data"
    return DataStore(str(dataDir)), str(dataDir)


def testAddUserAndListUsers(tmpPath: Path) -> None:
    """CLI should support creating and listing users."""
    store, dataDir = bootstrapStore(tmpPath)

    add_args = parseForTest(["--data-dir", dataDir, "add-user", "--name", "Alex", "--email", "alex@example.com"])
    ret = runCommand(add_args, store)
    assert ret == 0

    list_args = parseForTest(["--data-dir", dataDir, "list-users"])
    ret = runCommand(list_args, store)
    assert ret == 0
    assert len(store.listUsers()) == 1


def testAddProjectAndTaskFlow(tmpPath: Path) -> None:
    """CLI should create a user, then project, then task in sequence."""
    store, dataDir = bootstrapStore(tmpPath)

    assert runCommand(
        parseForTest(["--data-dir", dataDir, "add-user", "--name", "Alex", "--email", "alex@example.com"]),
        store,
    ) == 0

    assert runCommand(
        parseForTest(
            [
                "--data-dir",
                dataDir,
                "add-project",
                "--user",
                "Alex",
                "--title",
                "CLI Tool",
                "--description",
                "Summative",
                "--due-date",
                "2026-08-01",
            ]
        ),
        store,
    ) == 0

    assert runCommand(
        parseForTest(
            [
                "--data-dir",
                dataDir,
                "add-task",
                "--project",
                "CLI Tool",
                "--title",
                "Implement add-task",
                "--assigned-to",
                "Alex",
            ]
        ),
        store,
    ) == 0

    tasks = store.listTasks("CLI Tool")
    assert len(tasks) == 1
    assert tasks[0].title == "Implement add-task"


def testCompleteTaskCommand(tmpPath: Path) -> None:
    """complete-task command should mark a task completed."""
    store, dataDir = bootstrapStore(tmpPath)

    runCommand(parseForTest(["--data-dir", dataDir, "add-user", "--name", "Alex", "--email", "alex@example.com"]), store)
    runCommand(
        parseForTest(["--data-dir", dataDir, "add-project", "--user", "Alex", "--title", "CLI Tool"]),
        store,
    )
    runCommand(
        parseForTest(["--data-dir", dataDir, "add-task", "--project", "CLI Tool", "--title", "Implement add-task"]),
        store,
    )

    taskId = store.listTasks("CLI Tool")[0].id
    ret = runCommand(parseForTest(["--data-dir", dataDir, "complete-task", "--id", str(taskId)]), store)

    assert ret == 0
    assert store.listTasks("CLI Tool")[0].status == "completed"


def testInvalidProjectUserReturnsError(tmpPath: Path) -> None:
    """add-project should fail when the user does not exist."""
    store, dataDir = bootstrapStore(tmpPath)

    ret = runCommand(
        parseForTest(["--data-dir", dataDir, "add-project", "--user", "Missing", "--title", "CLI Tool"]),
        store,
    )
    assert ret == 1
