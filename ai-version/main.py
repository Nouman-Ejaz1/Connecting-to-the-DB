import os
import sqlite3
from contextlib import asynccontextmanager
from typing import Generator, Optional

from fastapi import Depends, FastAPI, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

# SQLite Database Configuration
DB_PATH = os.path.join(os.path.dirname(__file__), "tasks.db")


def get_db() -> Generator[sqlite3.Connection, None, None]:
    """Dependency that yields a database connection and safely closes it."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    """Initialize the database table and populate initial starter tasks if empty."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0
            )
        """)
        cursor.execute("SELECT COUNT(*) FROM tasks")
        count = cursor.fetchone()[0]

        if count == 0:
            cursor.executemany(
                "INSERT INTO tasks (title, done) VALUES (?, ?)",
                [
                    ("Learn FastAPI", 0),
                    ("Build CRUD API", 0),
                    ("Test the API", 0),
                ],
            )
            conn.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for handling startup and shutdown events."""
    init_db()
    yield


# FastAPI Application
app = FastAPI(title="Task CRUD API", lifespan=lifespan)


# Custom Validation Error Handler for consistent API responses
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    if request.method == "PUT":
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "Title cannot be empty"},
        )
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"error": "Title is required"},
    )


# Pydantic Schemas
class TaskCreate(BaseModel):
    title: str = Field(..., description="The title of the task")


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, description="The updated title of the task")
    done: Optional[bool] = Field(None, description="The updated completion status")


class TaskResponse(BaseModel):
    id: int
    title: str
    done: bool


# API Endpoints
@app.get(
    "/tasks",
    response_model=list[TaskResponse],
    summary="Get all tasks",
)
def get_tasks(db: sqlite3.Connection = Depends(get_db)):
    """Retrieve all tasks from the database."""
    cursor = db.cursor()
    cursor.execute("SELECT id, title, done FROM tasks")
    rows = cursor.fetchall()

    return [
        {
            "id": row["id"],
            "title": row["title"],
            "done": bool(row["done"]),
        }
        for row in rows
    ]


@app.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    summary="Get a task by ID",
)
def get_task(task_id: int, db: sqlite3.Connection = Depends(get_db)):
    """Retrieve a single task by its ID."""
    cursor = db.cursor()
    cursor.execute(
        "SELECT id, title, done FROM tasks WHERE id = ?",
        (task_id,),
    )
    row = cursor.fetchone()

    if not row:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Task not found"},
        )

    return {
        "id": row["id"],
        "title": row["title"],
        "done": bool(row["done"]),
    }


@app.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
)
def create_task(payload: TaskCreate, db: sqlite3.Connection = Depends(get_db)):
    """Create a new task with done initialized to False."""
    title = payload.title.strip()
    if not title:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "Title is required"},
        )

    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, done) VALUES (?, ?)",
        (title, 0),
    )
    db.commit()
    new_id = cursor.lastrowid

    return {
        "id": new_id,
        "title": title,
        "done": False,
    }


@app.put(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    summary="Update an existing task",
)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    db: sqlite3.Connection = Depends(get_db),
):
    """Update title and/or done status of an existing task."""
    cursor = db.cursor()
    cursor.execute(
        "SELECT id, title, done FROM tasks WHERE id = ?",
        (task_id,),
    )
    task = cursor.fetchone()

    if not task:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Task not found"},
        )

    if payload.title is not None:
        if not payload.title.strip():
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"error": "Title cannot be empty"},
            )
        updated_title = payload.title.strip()
    else:
        updated_title = task["title"]

    updated_done = payload.done if payload.done is not None else bool(task["done"])

    cursor.execute(
        "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
        (updated_title, int(updated_done), task_id),
    )
    db.commit()

    return {
        "id": task_id,
        "title": updated_title,
        "done": updated_done,
    }


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task by ID",
)
def delete_task(task_id: int, db: sqlite3.Connection = Depends(get_db)):
    """Delete a task by its ID."""
    cursor = db.cursor()
    cursor.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,),
    )
    if cursor.rowcount == 0:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Task not found"},
        )

    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
