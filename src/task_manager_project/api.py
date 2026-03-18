from fastapi import FastAPI, HTTPException, Request, Query
from fastapi.responses import JSONResponse
from typing import List, Optional
from task_system import TaskManager
import schemas
from custom_exceptions import TaskNotFoundError, InvalidInputError, InvalidStatusTransitionError

app = FastAPI(title="Task Management System API")
manager = TaskManager()

@app.exception_handler(TaskNotFoundError)
async def task_not_found_exception_handler(request: Request, exc: TaskNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})

@app.exception_handler(InvalidStatusTransitionError)
async def status_exception_handler(request: Request, exc: InvalidStatusTransitionError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

@app.exception_handler(InvalidInputError)
async def input_exception_handler(request: Request, exc: InvalidInputError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/tasks", response_model=schemas.TaskResponse, status_code=201)
def create_task(task_data: schemas.TaskCreate):
    return manager.create_task(task_data.title, task_data.owner, task_data.description)

@app.get("/tasks", response_model=List[schemas.TaskResponse])
def list_tasks(status: Optional[str] = None, owner: Optional[str] = None):
    return manager.list_tasks(status=status, owner=owner)

@app.get("/tasks/{task_id}", response_model=schemas.TaskResponse)
def get_task(task_id: int):
    return manager.get_task_by_id(task_id)

@app.patch("/tasks/{task_id}", response_model=schemas.TaskResponse)
def update_task(task_id: int, task_data: schemas.TaskUpdate):
    if not any([task_data.title, task_data.owner, task_data.description]):
        raise HTTPException(status_code=400, detail="No fields provided for update")
    return manager.update_task(task_id, task_data.title, task_data.owner, task_data.description)

@app.post("/tasks/{task_id}/status", response_model=schemas.TaskResponse)
def change_status(task_id: int, status_data: schemas.StatusUpdate):
    return manager.change_status(task_id, status_data.new_status)

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    manager.delete_task(task_id)
    return None