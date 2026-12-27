# Research answers

## 1. Preserving state across HTTP requests

HTTP is stateless in the sense that the protocol does not automatically remember previous requests from a client. Web applications therefore introduce mechanisms that associate separate requests with the same user or session. A common approach is to issue a session identifier in an HTTP cookie. The browser returns the cookie with later requests, enabling the server to retrieve the matching session information. In Django, the session middleware makes this information accessible through `request.session`. The default session backend maintains session data in a database, although alternative backends can use a cache or signed cookies. During authentication, Django verifies the supplied credentials and its login function records information identifying the authenticated user in the session. Authentication middleware then makes the user available through `request.user` on subsequent requests. Logging out removes the current session data. Secure applications should protect session cookies with HTTPS, appropriate cookie attributes, suitable expiry settings and protection against cross-site request forgery. Sessions are particularly useful for retaining authentication state, shopping baskets or temporary preferences without requiring the client to supply credentials with every request. Unlike session data, persistent records such as saved sticky notes belong in the application's database.

Sources:
- Django 5.2 documentation, [How to use sessions](https://docs.djangoproject.com/en/5.2/topics/http/sessions/).
- Django 5.2 documentation, [Using the Django authentication system](https://docs.djangoproject.com/en/5.2/topics/auth/default/).

## 2. Migrating a Django database to MariaDB

To configure Django to use MariaDB, first install and start a supported MariaDB server, create a database using an appropriate character set such as utf8mb4, and create a database account with permissions to access and modify that database. Install the Python database adapter mysqlclient, including any operating system dependencies it requires. Within the Django settings, configure the default database using the engine `django.db.backends.mysql`, which also supports MariaDB, and specify the database name, account, password, hostname and port. Credentials should preferably be loaded from environment variables rather than committed to source control. Once connectivity is established, run `python manage.py makemigrations` if models have changed. This generates migration files describing the required schema changes. Running `python manage.py migrate` applies outstanding migrations to the configured database, while `python manage.py showmigrations` allows the developer to inspect their status. Existing migration files should be retained and tracked in version control. If transitioning from SQLite and existing records must be preserved, back them up and plan a separate data export and import; applying schema migrations alone does not copy existing records between databases. Test the application against MariaDB and verify that records can be created, retrieved, edited and removed.

Sources:
- Django 5.2 documentation, [Databases](https://docs.djangoproject.com/en/5.2/ref/databases/).
- Django 5.2 documentation, [Migrations](https://docs.djangoproject.com/en/5.2/topics/migrations/).
- Django 5.2 documentation, [Settings: DATABASES](https://docs.djangoproject.com/en/5.2/ref/settings/#databases).
