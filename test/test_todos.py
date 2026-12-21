from test.test_main import client
from main import app
from fastapi import status
from router.auth import get_current_user
from database import SessionLocal
from models import Todos

def override_get_current_user():
    return {
        'id': 1,
        'username': 'testuser'
    }

def test_todo():
    db = SessionLocal()
    # delete id 101
    db.query(Todos).filter(Todos.id == 101).delete()

    todo = Todos(
        id = 101,
        title = 'testing',
        description = 'testing',
        priority = 5,
        completed = True,
        owner_id = 1
    )

    db.add(todo)
    db.commit()

app.dependency_overrides[get_current_user] = override_get_current_user

def test_read_todos():
    response = client.get('/')
    assert response.status_code == status.HTTP_200_OK

def test_read_specific_todos():
    response = client.get('/todo/101')
    assert response.status_code == status.HTTP_200_OK

"""
def test_create_todo():
    db = SessionLocal()
    # delete id 101
    db.query(Todos).filter(Todos.id == 0).delete()
    db.commit()

    req_data = {
        "title": "string",
        "description": "string",
        "priority": 1,
        "completed": 'true'
    }

    response = client.post('/create/', json = req_data)
    assert response.status_code == status.HTTP_201_CREATED
"""

def test_update_todo():

    req_data = {
        "description": "This is updated through PyTest"
    }

    response = client.put('/edit/101', json = req_data)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {'message': 'Todo updated successfully'}

def test_delete_todo():
    response = client.delete('/delete/3')
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {'message': 'Todo deleted successfully'}

