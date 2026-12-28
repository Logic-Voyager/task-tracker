from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

class Task(BaseModel):
    title: str
    description: str | None = None
    done: bool = False

app = FastAPI()
tasks = []

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/tasks")
def create_task(task: Task):
    task_dict = task.model_dump()
    task_dict["id"] = len(tasks) + 1
    tasks.append(task_dict)

    return {"message": "Task created successfully", "task": task_dict}

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise HTTPException(status_code=404, detail="Task not found")
