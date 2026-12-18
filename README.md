# Job Tracker

This web app with REST API lets you keep track of what jobs you applied to, a bit easier.

**Live demo:** https://job-tracker-b1s8.onrender.com (API docs at [/docs](https://job-tracker-b1s8.onrender.com/docs))

> It runs on Render's free plan, so the first load can take 30–60 seconds while the app wakes up.

## Features

With it, you can:
- put in your job applications
- filter applications based on specific status
- search applications by company name or position (partial, case-insensitive, works together with the status filter)
- update already existing ones
- delete them 

What info you can input:
- company name
- position you applied to
- application date
- status of it
- write some notes about it

## Tech stack

It uses :
- FastAPI with Python to handle requests
- Uvicorn to run server
- HTML and Javascript to handle frontend
- SQLModel and PostgreSQL for database 
- Docker so you can  run it with one basic command 

## How to run 

Make sure you have Git installed

Download this repo with `git clone https://github.com/Veslo11/job-tracker`

Then `cd job-tracker`

You can run it with Docker using 
```
docker compose up --build
```
This starts two containers: the app and a PostgreSQL database. Data is kept in the `pg-data` volume.
The default database user/password is `jobtracker`/`jobtracker`; you can change them by setting
`POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB` (for example in a `.env` file).

If you want to run the app without Docker, you need a PostgreSQL server running. The easiest way is to start just the database with Docker:
```
docker compose up -d db
```
Then run the app with
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```
The app connects to `postgresql+psycopg://jobtracker:jobtracker@localhost:5432/jobtracker` by default.
To use a different database, set the `DATABASE_URL` environment variable.

## Running tests

Tests need a PostgreSQL database called `jobtracker_test`. Their tables are wiped before every test, so it's kept separate from your real data.
With the `db` container running, create it once with:
```
docker compose exec db createdb -U jobtracker jobtracker_test
```
Then:
```
pip install -r requirements-dev.txt
pytest
```
Set `DATABASE_URL` to point the tests somewhere else.

After that, open up browser and go to http://127.0.0.1:8000/

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check that the app is running |
| GET | `/jobs` | List all jobs (filter with `?status=applied`, `interview`, `offer` or `rejected`; search with `?q=text&search_by=company` or `position`) |
| POST | `/jobs` | Add a new job |
| GET | `/jobs/{job_id}` | Get one job by its ID |
| PATCH | `/jobs/{job_id}` | Update some fields of a job |
| DELETE | `/jobs/{job_id}` | Delete a job |

### Searching

`GET /jobs` takes two optional query parameters for search:
- `q` is the text to look for (up to 100 characters). It matches anywhere in the field and ignores upper/lower case, so `soft` finds "Software Engineer".
- `search_by` is the field to search, either `company` (the default) or `position`. Any other value returns `422`.

Search and the status filter can be combined, for example:
```
GET /jobs?status=interview&q=soft&search_by=position
```

Interactive API docs are available at http://127.0.0.1:8000/docs
