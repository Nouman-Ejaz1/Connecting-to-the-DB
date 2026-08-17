# FastAPI CRUD API

A simple Task API made with Python, FastAPI and SQLite.

![Swagger UI](images/swagger_ui.png)

## What I used

* Python
* FastAPI
* Uvicorn
* SQLite

## Run it

Install the packages:

```bash
pip install fastapi uvicorn
```

Start the server:

```bash
uvicorn main:app --reload
```

It will run on:

```text
http://localhost:8000
```

Swagger:

```text
http://localhost:8000/docs
```

## Endpoints

```text
GET     /
GET     /health
GET     /tasks
GET     /tasks/{task_id}
POST    /tasks
PUT     /tasks/{task_id}
DELETE  /tasks/{task_id}
```

## Create a task

Send:

```json
{
  "title": "Learn SQLite"
}
```

The API creates the task, saves it in the database and gives it a new ID.

The `done` value starts as `false`.

## Update a task

You can update the title or the done status.

```json
{
  "title": "Learn SQLite better",
  "done": true
}
```

An empty title is rejected.

If the task does not exist, the API returns a 404 error.

## Delete a task

You can delete a task by using its ID.

If the task exists, the API returns `204 No Content`.

If it does not exist, the API returns a 404 error.

## Database

The tasks are stored in:

```text
tasks.db
```

The API uses SQLite queries to read, create, update and delete the tasks.

I also tested the database directly using SQL.

### Insert query

![Insert query](images/Insert_query.png)

### Insert query result

![Insert query result](images/insert_query_result.png)

### Update query

![Update query](images/update_query.png)

### Update query result

![Update query result](images/update_query_result.png)

### Delete query

![Delete query](images/Delete_query.png)

## What I learned

I started with the tasks stored in Python and then changed the API to use SQLite.

I learned how to use SQL queries from Python to get, insert, update and delete data.

I also tested the API endpoints and checked that the data stayed in the database after restarting the server.

## Project files

```text
main.py
Readme.md
tasks.db
images/
    Delete_query.png
    Insert_query.png
    insert_query_result.png
    swagger_ui.png
    update_query.png
    update_query_result.png
```
