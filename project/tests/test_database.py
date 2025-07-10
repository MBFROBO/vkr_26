import pytest
import uuid
import random
from sqlalchemy import Engine
from project.database import crud
from project.database import get_engine


uid_id = uuid.uuid4()
mod_id = "314d1d7c-66ed-41ca-bd2f-224659855727"

embedding = [round(random.uniform(-1, 1), 2) for _ in range(384)]


actions_create_data = (
    str(uid_id), 
    str(mod_id), 
    'get_user_profile', 
    'Get User Profile', 
    'Retrieves user profile information', 
    'GET', 
    '/api/v1/user/profile', 
    '{"user_id": "string"}', 
    str(embedding)
)

actions_update_data = (
    str(uid_id), 
    str(mod_id), 
    'login', 
    'User Login', 
    'Authenticates a user and returns a token', 
    'POST', 
    '/api/v1/auth/login', 
    '{"username": "string", "password": "string"}', 
    str(embedding)
)

@pytest.fixture(name="crud_fixture")
def crud_fixture():
    return crud()

def test_connect_db(crud_fixture):
    assert isinstance(get_engine(), Engine)

def test_table_actions_crud(crud_fixture):
    """
        Тестируем пайплайн crud pапросов к Actions
    """
    

    crud_fixture.create_actions(actions_create_data)
    result = crud_fixture.read_actions()
    print("create action:", result)

    crud_fixture.update_actions(actions_update_data)
    result = crud_fixture.read_actions()
    print("update action: ", result)

    crud_fixture.delete_actions(data = {"id": actions_update_data[0]})
    result = crud_fixture.read_actions()
    print("delete action: ", result)

