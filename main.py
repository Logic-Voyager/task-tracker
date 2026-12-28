from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import engine, Base, SessionLocal
#signup
from auth import password_hash
from models import TaskDB, UserDB
#login
from fastapi import Depends
from fastapi.security import OAuth2PasswordRequestForm
from auth import password_hash, create_token
#use of token
from fastapi.security import OAuth2PasswordBearer
from auth import SECRET_KEY
import jwt


from fastapi.staticfiles import StaticFiles

class Task(BaseModel):
    title: str
    description: str | None = None
    done: bool = False

class UserCreate(BaseModel):
    username: str
    password: str


app = FastAPI()

# Protect the task routes, so only logged-in users can use them.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user_id(token: str = Depends(oauth2_scheme)):
    try:
        data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return int(data["sub"])
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

Base.metadata.create_all(bind=engine)
# tasks = []
# next_id = 1

@app.get("/health")
def health():
    return {"status": "ok"}

# # create a new task
# @app.post("/tasks")
# def create_task(task: Task):
#     global next_id
#     task_dict = task.model_dump()
#     task_dict["id"] = next_id
#     next_id += 1
#     tasks.append(task_dict)

#     return {"message": "Task created successfully", "task": task_dict}

# create a new task connected to database
@app.post("/tasks")
def create_task(task: Task, user_id: int = Depends(get_current_user_id)):
    with SessionLocal() as db:
        new_task = TaskDB(**task.model_dump(), owner_id=user_id)
        db.add(new_task)
        db.commit()
        db.refresh(new_task)

    return {"message": "Task created successfully", "task": new_task}

# @app.get("/tasks")
# # to get all tasks
# def get_all_tasks():
#     return tasks

@app.get("/tasks")
# to get all tasks
def get_all_tasks(user_id: int = Depends(get_current_user_id)):
    with SessionLocal() as db:
        tasks = db.query(TaskDB).filter(TaskDB.owner_id == user_id).all()
    return tasks

# @app.get("/tasks/{task_id}")
# # to get a specific task by ID
# def get_task(task_id: int):
#     for task in tasks:
#         if task["id"] == task_id:
#             return task
#     raise HTTPException(status_code=404, detail="Task not found")


@app.get("/tasks/{task_id}")
# to get a specific task by ID
def get_task(task_id: int, user_id: int = Depends(get_current_user_id)):
    with SessionLocal() as db:
        task= db.get(TaskDB, task_id)

    if task is None or task.owner_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

# # updating task
# @app.put("/tasks/{task_id}")
# def update_task(task_id: int, update: Task):
#     for task in tasks:
#         if task["id"] == task_id:
#             task.update(update.model_dump())
#             return{"message": "Task updated successfully", "task": task}
#     raise HTTPException(status_code=404, detail="Task not found")

# updating task
@app.put("/tasks/{task_id}")
def update_task(task_id: int, update: Task, user_id: int = Depends(get_current_user_id)):
    with SessionLocal() as db:
        task = db.get(TaskDB, task_id)
        if task is None or task.owner_id != user_id:
            raise HTTPException(status_code=404, detail="Task not found")
        task.title = update.title
        task.description = update.description
        task.done = update.done
        db.commit()
        db.refresh(task)
    return {"message": "Task updated successfully", "task": task}


# # deleting task
# @app.delete("/tasks/{task_id}")
# def delete_task(task_id: int):
#     for task in tasks:
#         if task["id"] == task_id:
#             tasks.remove(task)
#             return {"message": "Task deleted successfully"}
#     raise HTTPException(status_code = 404, detail = "Task not found")


# deleting task
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, user_id: int = Depends(get_current_user_id)):
    with SessionLocal() as db:
        task = db.get(TaskDB, task_id)
        if task is None or task.owner_id != user_id:
            raise HTTPException(status_code=404, detail="Task not found")
        db.delete(task)
        db.commit()
    return {"message": "Task deleted successfully"}


# endpoint for signups
@app.post("/signup", status_code=201)
def signup(user: UserCreate):
    with SessionLocal() as db:
        # 1. is username already taken?
        exist = db.query(UserDB).filter(UserDB.username == user.username).first()
        if exist is not None:
            raise HTTPException(status_code=400, detail="Username already exists")
        
        # 2. hash the password
        hashed = password_hash.hash(user.password)

        # 3. save the new user
        new_user = UserDB(username=user.username, hashed_password = hashed)
        db.add(new_user)
        db.commit()

     # 4. reply without the password
    return {"message": "User created successfully", "username": user.username}


# endpoints for login
@app.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    with SessionLocal() as db:
        user = db.query(UserDB).filter(UserDB.username == form.username).first()

    if user is None or not password_hash.verify(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Wrong username or password")

    return {"access_token": create_token(user.id), "token_type": "bearer"}


# test case
@app.get("/me")
def me(user_id: int = Depends(get_current_user_id)):
    return {"user_id": user_id}


#Ownership: save owner_id on new tasks, and let each user see and change only their own.

app.mount("/", StaticFiles(directory="static", html=True), name="static")