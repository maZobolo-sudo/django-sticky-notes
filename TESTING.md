# Sticky Notes — Part 2 test plan

The original Part 1 app and its use case, sequence and class diagrams are
retained. Test coverage is expanded without changing the user interface,
database model or application workflows.

## Coverage by use case

| Use case | Main checks |
| --- | --- |
| View note list | List renders; saved title appears; empty state displays. |
| View note details | Title and content appear; missing note returns 404; unsafe HTML is escaped. |
| Create note | Form renders; valid note is persisted; redirect works; invalid title/content and maximum length are validated. |
| Edit note | Existing data populates the form; valid edits persist; invalid edits leave the record unchanged. |
| Delete note | GET shows confirmation without changing data; POST removes the note and redirects. |

Additional checks cover the Note model fields, timestamps, note ordering, form
behaviour, URL resolution, unsupported HTTP methods and CSRF protection.

## Running tests

From the project folder, with Django installed:

```powershell
python manage.py test notes --verbosity 2
```

The test runner creates an isolated database and removes it afterwards.
The test suite does not require a superuser or a running development server.

## Manual testing checklist

Run `python manage.py migrate` and `python manage.py runserver`, then open
http://127.0.0.1:8000/ (or the alternate port shown in the terminal).

Complete and record your own browser check before requesting review.

| Test action | Expected outcome | Your result |
| --- | --- | --- |
| Open the application | Notes board appears with no error | |
| Create a note titled "Study" | Note saves and its details display | |
| Return to the home page | New note appears in the list | |
| Open the note | Correct title and content display | |
| Edit the title and content | Changed values display | |
| Try saving a blank title | Validation prevents saving | |
| Open Delete and select Cancel | Note remains available | |
| Confirm Delete | Note disappears from the list | |
| Save another note; restart server | Remaining note still exists | |

The Part 1 application was manually checked by the student for CRUD. Repeat
these checks against the final project before submission. The blank result
column is intentional; do not record an outcome you have not verified.

## Recorded automated results

- Django system check: no issues.
- Migration consistency check: no changes detected.
- Django test suite: 33 tests passed (6 model, 7 form, 5 URL, 15 view).
- Independent live HTTP smoke check: board and CSS, create, read, update,
  invalid edit, persistence after restart, and delete passed.

The HTTP smoke check is supplementary automated verification; it does not
substitute for the student's manual browser checklist above.
