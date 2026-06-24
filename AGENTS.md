# AGENTS.md

## Project Overview

`uncle-auth` is a Flask membership application for register, login, and change-password workflows.

## Project Structure

- `app.py` - web routes only; keep this layer slim and delegate account behavior to `accounts.py`.
- `accounts.py` - business logic for register, authenticate, and change_password.
- `security.py` - password hashing and verification.
- `storage.py` - read and write `users.json`.
- `templates/` - Jinja2 web pages.
- `tests/` - integration tests run with `pytest`.

## Coding Standards

- Routes must not call `storage.py` or `security.py` directly; route account operations through `accounts.py`.
- Always hash passwords before storing them. Never store plain-text passwords.
- Every new feature must include tests.
- Existing tests must continue to pass.

## Common Commands

- Install dependencies: `pip install -r requirements.txt`
- Run the app: `python app.py` (opens http://localhost:5000)
- Run tests: `pytest -v`

## Git Workflow

- Do not work directly on `main`; create a new branch before making changes.
- Name branches as `feature/<short-name>` or `fix/<short-name>`.
- Use Conventional Commits:
  - `feat:` for new functionality
  - `fix:` for bug fixes
  - `refactor:` for structural changes
  - `test:` for adding or updating tests
  - `docs:` for documentation changes
- Keep commits atomic: one commit should cover one logical change.
- Before opening a PR, run `pytest` and confirm it passes.
- PR descriptions must include:
  - What: what changed
  - Why: why it changed
  - Test plan: how it was tested
