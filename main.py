from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
import models
from models import Todos, Users
from database import engine, SessionLocal
from typing import Annotated, Optional
from fastapi.responses import JSONResponse
from router import auth, admin
from router.auth import get_current_user

app = FastAPI()
models.Base.metadata.create_all(bind=engine)
app.include_router(auth.router)
app.include_router(admin.router)

class Todo(BaseModel):
    title: str
    description: str = Field(max_length = 100)
    priority: int = Field(gt=0, lt=6)
    completed: bool

class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = Field(default=None, max_length=100)
    priority: Optional[int] = Field(default=None, gt=0, lt=6)
    completed: Optional[bool] = None

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

# read the data
@app.get('/')
def read_todos(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication')

    return db.query(Todos).filter((Todos.owner_id == user.get('id'))).all()

# read the data with id
@app.get('/todo/{todo_id}')
def read_specific_todos(user: user_dependency, db: db_dependency, todo_id: int):
    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication')

    specific_todo =  db.query(Todos).filter((Todos.owner_id == user.get('id'))).filter(Todos.id == todo_id).first()

    if specific_todo is not None:
        return specific_todo
    else:
        raise HTTPException(status_code=404, detail='Todo not found')

# create the data
@app.post('/create/')
def create_todos(user: user_dependency, db: db_dependency, new_todo: Todo):

    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication')

    todo_model = Todos(**new_todo.model_dump(), owner_id = user.get('id'))
    db.add(todo_model)
    db.commit()

    return JSONResponse(status_code=201, content={'message': 'Todo created successfully'})

# update the data
@app.put('/edit/{todo_id}')
def update_todo(user: user_dependency, db: db_dependency, todo_id: int, update_todo: TodoUpdate):

    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication')

    todo =  db.query(Todos).filter((Todos.owner_id == user.get('id'))).filter(Todos.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code=404, detail='Todo not found')

    update_data = update_todo.model_dump(exclude_unset=True)
    for key,value in update_data.items():
        setattr(todo, key, value)

    db.commit()
    return JSONResponse(status_code=200, content={'message': 'Todo updated successfully'})

# delete the data
@app.delete('/delete/{todo_id}')
def delete_todo(user: user_dependency, db: db_dependency, todo_id: int):

    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication')
    
    todo =  db.query(Todos).filter((Todos.owner_id == user.get('id'))).filter(Todos.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code=404, detail='Todo not found')

    db.query(Todos).filter((Todos.owner_id == user.get('id'))).filter(Todos.id == todo_id).delete()
    db.commit()

    return JSONResponse(status_code=200, content={'message': 'Todo deleted successfully'})

# get the logged in user
@app.get('/user')
def get_user(user: user_dependency, db: db_dependency):

    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication')

    return db.query(Users).filter((Users.id == user.get('id'))).all()

