from fastapi import FastAPI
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
