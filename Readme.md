# FastAPI CRUD API

A simple Task API made with Python and FastAPI.

![Swagger UI](images/swagger_ui.png)

## What I used

* Python
* FastAPI
* Uvicorn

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
  "title": "go to the market"
}
```

The API creates the task with a new ID and `done` starts as `false`.

## Update a task

You can update the title or done status.

```json
{
  "title": "Buy groceries",
  "done": true
}
```

## Notes

The tasks are stored in a Python list for now, so they disappear when the server is stopped.

This project was built step by step to practice CRUD APIs with FastAPI.



## AI vs Me

I gave the same CRUD API task to an AI after building my own version. I kept the AI code in `ai-version/` and compared both versions.

### Prompt I used

> Build a FastAPI CRUD Task API in Python. Use an in-memory list and include GET `/`, GET `/health`, GET `/tasks`, GET `/tasks/{task_id}`, POST `/tasks`, PUT `/tasks/{task_id}` and DELETE `/tasks/{task_id}`. Tasks should have `id`, `title` and `done`. POST should return 201 and reject a missing or empty title with 400. PUT should update a task and return 404 if it does not exist. DELETE should return 204 and 404 when the task does not exist.Include Swagger UI, and keep the project clean and professional without using a database.

### What I found

* **AI did better:** It used Pydantic models, better validation and much better Swagger documentation. Its comments also made the code easier to scan.
* **AI added things I didn't ask for:** It added timestamps, descriptions, search, filtering, pagination and a statistics endpoint.
* **My prompt missed:** I said to make it professional but didn't clearly say not to add extra features. The AI made those decisions itself.

For the rematch, I would make the scope stricter and clearly tell the AI to keep only the required fields and endpoints.
