# Job Tracker

This web app with REST API lets you keep track of what jobs you applied to, a bit easier.

## Features

With it, you can:
- put in your job applications
- filter applications based on specific status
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
- SQLModel and SQLite for database 
- Docker so you can  run it with one basic command 

## How to run 

Make sure you have Git installed

Download this repo with `git clone https://github.com/Veslo11/job-tracker`

Then `cd job-tracker`

You can run it with Docker using 
```
docker volume create job-data
docker compose up --build
```

If you don't have Docker and want to run it without it, you can do so with 
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

After that, open up browser and go to http://127.0.0.1:8000/

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check that the app is running |
| GET | `/jobs` | List all jobs (filter with `?status=applied`, `interview`, `offer` or `rejected`) |
| POST | `/jobs` | Add a new job |
| GET | `/jobs/{job_id}` | Get one job by its ID |
| PATCH | `/jobs/{job_id}` | Update some fields of a job |
| DELETE | `/jobs/{job_id}` | Delete a job |

Interactive API docs are available at http://127.0.0.1:8000/docs
