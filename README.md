# Flask JWT Notes API

## Description

This project is a Flask REST API for a personal notes application. Users can register and log in, then create, read, update, and delete their own notes. The API uses JSON Web Tokens (JWT) to authenticate requests to protected endpoints, and each note is associated with its owner so users cannot access or change other users' notes.

The application uses Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-Bcrypt, Flask-JWT-Extended, and SQLite. Passwords are stored as bcrypt hashes rather than plain text.

## Requirements

- Python 3.12
- Pipenv

The Python version is specified in the `Pipfile`.

## Installation

1. Clone the repository and enter the project directory:

   ```bash
   git clone https://github.com/geofrey-ndungi/flask-c10-summative-lab-sessions-and-jwt-clients.git
   cd flask-c10-summative-lab-sessions-and-jwt-clients
   ```

2. Install Pipenv if it is not already installed:

   ```bash
   python3.12 -m pip install --user pipenv
   ```

3. If another Python virtual environment is active, deactivate it. If a `.venv/` from a different Python version already exists in the project, rename it first (for example, `mv .venv .venv-old`). Then create the project environment with Python 3.12 and install the locked dependencies:

   ```bash
   export PIPENV_IGNORE_VIRTUALENVS=1
   export PIPENV_VENV_IN_PROJECT=1
   pipenv --python 3.12
   pipenv sync
   pipenv run python --version
   ```

   Confirm the final command reports Python 3.12.

4. Apply the existing database migrations:

   ```bash
   pipenv run flask --app app db upgrade
   ```

   The repository already contains a `migrations/` directory, so `flask db init` is not needed.

5. (Optional) Add sample users and notes to a fresh database:

   ```bash
   pipenv run python seed.py
   ```

   The sample accounts use the password `password`. Seeding is for local development; do not use these credentials in a deployed application.

## Running the application

Start the Flask API from the project directory:

```bash
pipenv run python app.py
```

The API is available at `http://127.0.0.1:5000`. To stop the development server, press `Ctrl+C`.

## API endpoints

All request and response bodies use JSON. The `/`, `/signup`, and `/login` endpoints are public. The `/me` and `/notes` endpoints require a valid access token.

| Method | Endpoint | Description | Authentication |
| --- | --- | --- | --- |
| `GET` | `/` | Welcome message | No |
| `POST` | `/signup` | Register a user | No |
| `POST` | `/login` | Authenticate and receive an access token | No |
| `GET` | `/me` | Get the authenticated user's details | Yes |
| `GET` | `/notes?page=1&per_page=10` | Get the authenticated user's paginated notes | Yes |
| `POST` | `/notes` | Create a note | Yes |
| `GET` | `/notes/<id>` | Get one of the authenticated user's notes | Yes |
| `PATCH` | `/notes/<id>` | Update one of the authenticated user's notes | Yes |
| `DELETE` | `/notes/<id>` | Delete one of the authenticated user's notes | Yes |

### Example requests

Register a user:

```http
POST /signup
Content-Type: application/json

{
  "username": "alex",
  "password": "choose-a-password"
}
```

Log in to receive a token:

```http
POST /login
Content-Type: application/json

{
  "username": "alex",
  "password": "choose-a-password"
}
```

Send the returned token when calling a protected endpoint:

```http
Authorization: Bearer <access-token>
```

Create a note:

```http
POST /notes
Authorization: Bearer <access-token>
Content-Type: application/json

{
  "title": "Plan for the week",
  "content": "Finish the Flask lab."
}
```

`PATCH /notes/<id>` accepts either or both of the `title` and `content` fields. The notes list accepts `page` and `per_page` query parameters; the default page size is 10.

## Data model and authorization

- A user has a unique username and a bcrypt-hashed password.
- A note has an `id`, `title`, `content`, and `user_id` foreign key.
- Protected requests identify the user from the JWT. Note queries are scoped to that user, so a user cannot read, update, or delete another user's notes.

The configured JWT secret is a development value. Replace it with a strong secret before deployment, and do not commit real credentials.
