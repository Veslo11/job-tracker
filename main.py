from contextlib import asynccontextmanager
from datetime import date
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, col, create_engine, select
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from enum import Enum
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://jobtracker:jobtracker@localhost:5432/jobtracker",
)
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

class Status(str, Enum):
    applied="applied"
    interview="interview"
    offer="offer"
    rejected="rejected"

class SearchField(str, Enum):
    company="company"
    position="position"

class JobBase(SQLModel):
    company: str
    position: str
    status: Status = Status.applied  # applied, interview, offer, rejected
    date_applied: date = Field(default_factory=date.today)
    notes: Optional[str] = None


class Job(JobBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class JobCreate(JobBase):
    pass


class JobUpdate(SQLModel):
    company: Optional[str] = None
    position: Optional[str] = None
    status: Optional[Status] = None
    date_applied: Optional[date] = None
    notes: Optional[str] = None


def get_session():
    with Session(engine) as session:
        yield session


@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield


app = FastAPI(title="Job Tracker", lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse("static/index.html")

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/jobs", response_model=Job, status_code=201)
def create_job(job: JobCreate, session: Session = Depends(get_session)):
    db_job = Job.model_validate(job)
    session.add(db_job)
    session.commit()
    session.refresh(db_job)
    return db_job


@app.get("/jobs", response_model=list[Job])
def list_jobs(
    status: Optional[Status] = None,
    q: Optional[str] = Query(default=None, max_length=100),
    search_by: SearchField = SearchField.company,
    session: Session = Depends(get_session),
):
    query = select(Job)

    if status is not None:
        query = query.where(Job.status == status)

    if q and q.strip():
        # Escape LIKE wildcards so "%" and "_" typed by the user match literally
        term = q.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        column = col(Job.company) if search_by == SearchField.company else col(Job.position)
        query = query.where(column.ilike(f"%{term}%", escape="\\"))

    return session.exec(query).all()


@app.get("/jobs/{job_id}", response_model=Job)
def get_job(job_id: int, session: Session = Depends(get_session)):
    job = session.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.patch("/jobs/{job_id}", response_model=Job)
def update_job(job_id: int, changes: JobUpdate, session: Session = Depends(get_session)):
    job = session.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    job.sqlmodel_update(changes.model_dump(exclude_unset=True))
    session.add(job)
    session.commit()
    session.refresh(job)
    return job


@app.delete("/jobs/{job_id}", status_code=204)
def delete_job(job_id: int, session: Session = Depends(get_session)):
    job = session.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    session.delete(job)
    session.commit()