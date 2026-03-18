Task Management API Documentation
How to Run

    Install dependencies: pip install fastapi uvicorn pydantic

    Start server: uvicorn api:app --reload

    Interactive Docs: Go to http://127.0.0.1:8000/docs

Key Endpoints

Method	Endpoint	Description

GET	/tasks	List all tasks (supports ?owner= and ?status= filters)

POST	/tasks	Create a new task

PATCH	/tasks/{id}	Update task details

POST	/tasks/{id}/status	Transition task through workflow

DELETE	/tasks/{id}	Remove a task

