from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from models import Users
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from typing import Annotated
from sqlalchemy.orm import Session
from database import SessionLocal
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt
from datetime import timedelta, datetime, timezone
from router.auth import get_current_user
from models import Todos

router = APIRouter(prefix='/auth', tags=['auth'])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

# read the data as admin
@router.get('/admin/todo')
def read_todos(user: user_dependency, db: db_dependency):
    if (user.get('role') or '').lower() != 'admin':
        raise HTTPException(status_code=401, detail='Failed Authentication')

    return db.query(Todos).all()

# delete the data by admin
@router.delete('/admin/delete/{todo_id}')
def delete_todo_by_admin(user: user_dependency, db: db_dependency, todo_id: int):

    if (user.get('role') or '').lower() != 'admin':
        raise HTTPException(status_code=401, detail='Failed Authentication. Only Admin can delete')
    
    todo =  db.query(Todos).filter(Todos.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code=404, detail='Todo not found')

    db.query(Todos).filter(Todos.id == todo_id).delete()

    db.commit()
    return JSONResponse(status_code=200, content={'message': 'Todo deleted successfully'})