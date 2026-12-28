# Task Tracker API

A REST API for managing personal tasks. Users sign up, log in and get a JWT, and each user can see and change only their own tasks.

## Features

- User signup with Argon2 password hashing
- Login that returns a JWT, valid for 30 minutes
- Create, list, view, update and delete tasks
- Per-user access control: another user’s task returns `404`
- MySQL storage that persists across restarts
- One-command setup with Docker Compose

## Tech stack

Python 3.12, FastAPI, SQLAlchemy, MySQL, PyJWT, pwdlib, Docker

## Run with Docker

You need [Git](https://git-scm.com/) and [Docker Desktop](https://www.docker.com/products/docker-desktop/).

1. Clone the repository:

   ```bash
   git clone https://github.com/Logic-Voyager/task-tracker.git
   cd task-tracker
   ```

2. Create a `.env` file in the project folder:

   ```
   DB_PASSWORD=choose_a_password_using_letters_and_numbers
   SECRET_KEY=paste_a_long_random_string
   ```

   To generate a secret key:

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

3. Start the app and database:

   ```bash
   docker compose up --build
   ```

4. Open <http://localhost:8000> for the app, or <http://localhost:8000/docs> for the API docs.

You need Python 3.12 and a running MySQL server.

1. Create the database: `CREATE DATABASE task_tracker;`
2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   source .venv/bin/activate     # macOS or Linux
   ```

3. Install the libraries: `pip install -r requirements.txt`
4. Add these to `.env`:

   ```
   DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/task_tracker
   SECRET_KEY=paste_a_long_random_string
   ```

5. Start the server: `fastapi dev main.py`

## API endpoints

| Method | Path | Description | Token needed |
|---|---|---|---|
| GET | `/health` | Check that the API is running | No |
| POST | `/signup` | Create a user | No |
| POST | `/login` | Get an access token | No |
| POST | `/tasks` | Create a task | Yes |
| GET | `/tasks` | List your tasks | Yes |
| GET | `/tasks/{task_id}` | View one task | Yes |
| PUT | `/tasks/{task_id}` | Replace a task’s details | Yes |
| DELETE | `/tasks/{task_id}` | Delete a task | Yes |

## Example

In `/docs`, sign up with `POST /signup`, click **Authorize** to log in, then send this to `POST /tasks`:

```json
{
  "title": "Study DSA",
  "description": "Solve two array problems",
  "done": false
}
```

## Project structure

```
main.py              API routes and request models
auth.py              Password hashing and token creation
database.py          Database connection
models.py            Database tables
Dockerfile           App image
docker-compose.yml   App and MySQL services
requirements.txt     Python libraries
```

## Possible improvements

- Automated tests
- Database migrations with Alembic
- Pagination for the task list
- Cloud deployment