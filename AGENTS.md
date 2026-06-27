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

## Review Rules

  For every code review, check:

  1. Security
  2. Performance
  3. Maintainability
  4. Upgrade safety
  5. Test coverage

  Security review must include:

  - OWASP Top 10 risks relevant to Flask web apps.
  - Authentication correctness.
  - Authorization and session handling.
  - Input validation.
  - Secret management.
  - Password handling and hashing.
  - Avoiding sensitive information leaks in error messages.
  - Ensuring account state changes are persisted safely.

  When reviewing authentication code:

  - Failed login behavior must not reveal whether a username exists.
  - Passwords must never be stored, logged, returned, or asserted in plaintext.
  - Login, logout, password change, and account lockout flows must be covered by tests.
  - Routes must delegate account logic to `accounts.py`; routes must not call `storage.py` or `security.py` directly.

  When reviewing dependencies or framework usage:

  - Prefer stable, documented Flask/Werkzeug APIs.
  - Flag deprecated APIs or patterns that may break during upgrades.
  - Avoid adding new dependencies unless clearly justified.