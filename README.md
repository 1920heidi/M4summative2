# Python Project Management CLI Tool

A modular command-line app for managing users, projects, and tasks with JSON persistence.

## Features

- OOP model design with class relationships:
  - `Person -> User` inheritance
  - One-to-many: `User -> Projects`
  - One-to-many: `Project -> Tasks`
- CLI with `argparse` subcommands for add, list, and update flows.
- JSON file storage with missing/malformed file safeguards.
- External package usage with `rich` tables for readable output.
- Unit tests for model logic and CLI behavior using `pytest`.

## Project Structure

```text
.
├── main.py
├── models/
│   ├── __init__.py
│   ├── person.py
│   ├── user.py
│   ├── project.py
│   └── task.py
├── utils/
│   ├── __init__.py
│   └── storage.py
├── data/
│   ├── users.json
│   ├── projects.json
│   └── tasks.json
├── tests/
│   ├── test_models.py
│   └── test_cli.py
├── requirements.txt
└── README.md
```

## Setup Instructions

1. Create and activate a virtual environment (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## How To Run CLI Commands

Examples:

```bash
python3 main.py add-user --name "Alex" --email "alex@example.com"
python3 main.py add-project --user "Alex" --title "CLI Tool" --description "Summative project" --due-date "2026-08-01"
python3 main.py add-task --project "CLI Tool" --title "Implement add-task" --assigned-to "Alex"
python3 main.py list-users
python3 main.py list-projects
python3 main.py list-tasks --project "CLI Tool"
python3 main.py update-task --id 1 --status in-progress
python3 main.py complete-task --id 1
```

Use `--data-dir` if you want to store data somewhere else:

```bash
python3 main.py --data-dir ./data add-user --name "Sam" --email "sam@example.com"
```

## Running Tests

```bash
pytest -q
```

## Known Issues

- Project lookup is currently by title string; duplicate titles are blocked to avoid ambiguity.
- Due dates are stored as plain strings; no strict date validation is applied yet.
- No authentication/authorization layer exists; this is a local single-admin CLI prototype.

## Debugging Notes

- `run_command` returns status codes (`0` success, `1` validation/storage error, `2` unknown command).
- Rich-formatted error messages are printed for invalid operations.

## GitHub Submission Checklist

- Source code included.
- Data JSON files included.
- `README.md` included.
- `requirements.txt` included.
- Tests included in `tests/`.

When ready, initialize git, commit, push to a public GitHub repo, and submit the repository link.
