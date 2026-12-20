from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from models import Users, Todos
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from typing import Annotated, Optional
from sqlalchemy.orm import Session
from database import SessionLocal
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt
from datetime import timedelta, datetime, timezone

router = APIRouter(prefix='/auth', tags=['auth'])

bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
OAuth2_bearer = OAuth2PasswordBearer(tokenUrl='auth/login')

SECRET_KEY = 'bb2413150c61278ccae23683c57a24f40af444fdfa3f4166135f9f21efbb55a7'
ALGORITHM = 'HS256'

class CreateUser(BaseModel):
    email: str
    username: str
    firstname: str
    lastname: str
    hash_password: str
    role: str
    phone_number: str

class UserUpdate(BaseModel):
    email: Optional[str] = None
    username: Optional[str] = None
    firstname: Optional[str] = Field(default=None, max_length=20)
    lastname:  Optional[str] = Field(default=None, max_length=20)
    phone_number: Optional[str] = None

class UpdatePassword(BaseModel):
    current_password: str
    new_password: str

def authenticate_user(username, password, db):
    user =  db.query(Users).filter(Users.username == username).first()
    if user is None:
        return False
    if bcrypt_context.verify(password, user.hash_password):
        return user
    return False

def create_access_token(username: str, user_id: int, role: str, expires_delta: timedelta):
    expires = datetime.now(timezone.utc) + expires_delta 
    encode = {'sub': username, 'id': user_id, 'role': role, 'exp': expires}
    # encode.update({'exp': expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: Annotated[str, Depends(OAuth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=ALGORITHM)
        username: str = payload.get('sub')
        user_id: int = payload.get('id')
        role: str = payload.get('role')
        if username is None or user_id is None:
            raise HTTPException(status_code=401, detail='Could not validate credentials')
        else:
            return {'username': username, 'id': user_id, 'role': role}
    except:
        raise HTTPException(status_code=401, detail='Could not validate credentials')


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

@router.get('/')
def authentication():
    return {'user': 'authentication'}

@router.post('/createuser')
def createuser(db: db_dependency, new_user: CreateUser):
    user_model = Users(
        email = new_user.email,
        username = new_user.username,
        firstname = new_user.firstname,
        lastname = new_user.lastname,
        hash_password = bcrypt_context.hash(new_user.hash_password),
        is_active = True,
        role = new_user.role,
        phone_number = new_user.phone_number
    )
    db.add(user_model)
    db.commit()

    return JSONResponse(status_code=201, content={'message': 'User created successfully'})


# built in form used to use OAuth2PasswordRequestForm
@router.post('/login')
def login_user(db: db_dependency, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):

    user = authenticate_user(form_data.username, form_data.password, db)

    if not user :
        return JSONResponse(status_code=401, content={'message': 'Failed Authentication'})

    token = create_access_token(user.username, user.id, user.role, timedelta(minutes=30))
    return {'access_token': token, 'token_type': 'bearer'}

# update the user
@router.put('/edituser')
def update_user(user: user_dependency, db: db_dependency, update_user: UserUpdate):

    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication')

    user =  db.query(Users).filter((Users.id == user.get('id'))).first()
    update_data = update_user.model_dump(exclude_unset=True)
    for key,value in update_data.items():
        setattr(user, key, value)

    db.commit()
    return JSONResponse(status_code=200, content={'message': 'User updated successfully'})

# update the password
@router.put('/passwordchange')
def update_password(user: user_dependency, db: db_dependency, update_pasword: UpdatePassword):

    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication')

    user =  db.query(Users).filter((Users.id == user.get('id'))).first()

    if not bcrypt_context.verify(update_pasword.current_password, user.hash_password):
        raise HTTPException(status_code=401, detail='Wrong Password')

    user.hash_password = bcrypt_context.hash(update_pasword.new_password)

    db.add(user)
    db.commit()
    return JSONResponse(status_code=200, content={'message': 'Password updated successfully'})