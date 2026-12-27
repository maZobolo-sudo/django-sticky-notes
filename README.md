# Sticky Notes — Django Application Parts 1 and 2

A small Django application that lets a user create, read, update and delete
sticky notes. The notes are stored in SQLite using Django's ORM.

## Requirements

- Python 3.10 or later
- Django 5.2 (installed using requirements.txt)

## Run locally (Windows PowerShell)

From the folder containing manage.py:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py runserver
```

Visit http://127.0.0.1:8000/ and use New note to create a note.
If activation is blocked, use `venv\Scripts\python.exe` in place of python.
On macOS/Linux use `python3 -m venv venv` and `source venv/bin/activate`.

## Features and structure

- `sticky_notes/`: project configuration and main URLs.
- `notes/models.py`: Note model with title, content and timestamps.
- `notes/forms.py`: ModelForm for note creation and editing.
- `notes/views.py`: list, detail, create, update and delete views.
- `notes/urls.py`: application routes.
- `notes/templates/`: shared base template and individual pages.
- `notes/static/notes/styles.css`: responsive sticky-note styling.
- `notes/migrations/`: database schema migration.
- `notes/tests.py`: automated tests.
- `diagrams/`: use case, sequence and class diagrams.
- `research_answers.md`: the two research answers with sources.

## Verify

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

The application is intended for local development and uses a shared note
board, not private per-user accounts. Deleting a note requires confirmation
and a POST request. The admin interface is optional; to use it, run
`python manage.py createsuperuser` and visit /admin/.

The virtual environment, local database, caches and collected static files
are deliberately excluded. Django regenerates them locally. Do not deploy
these development settings publicly without configuring production security.

## Part 2: Test coverage

Run the expanded test suite with:

```powershell
python manage.py test notes --verbosity 2
```

The suite groups model, form, URL and view tests into four TestCase classes.
It covers the five use cases in the original use case diagram, including
validation errors, non-existent notes, deletion confirmation and CSRF checks.
Django uses an isolated database when running these tests.

See TESTING.md for the test plan and a manual test checklist.
