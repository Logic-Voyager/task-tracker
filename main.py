from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import engine, Base
import models

class Task(BaseModel):
    title: str
    description: str | None = None
    done: bool = False

app = FastAPI()
Base.metadata.create_all(bind=engine)
tasks = []
next_id = 1

@app.get("/health")
def health():
    return {"status": "ok"}

# create a new task
@app.post("/tasks")
def create_task(task: Task):
    global next_id
    task_dict = task.model_dump()
    task_dict["id"] = next_id
    next_id += 1
    tasks.append(task_dict)

    return {"message": "Task created successfully", "task": task_dict}

@app.get("/tasks")
# to get all tasks
def get_all_tasks():
    return tasks

@app.get("/tasks/{task_id}")
# to get a specific task by ID
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise HTTPException(status_code=404, detail="Task not found")


# updating task
@app.put("/tasks/{task_id}")
def update_task(task_id: int, update: Task):
    for task in tasks:
        if task["id"] == task_id:
            task.update(update.model_dump())
            return{"message": "Task updated successfully", "task": task}
    raise HTTPException(status_code=404, detail="Task not found")

# deleting task
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return {"message": "Task deleted successfully"}
    raise HTTPException(status_code = 404, detail = "Task not found")
