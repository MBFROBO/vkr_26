import pytest
import uuid
import random
from sqlalchemy import Engine
from project.database import crud
from project.database import get_engine, get_enginge_modula
from project.database import Module_action, Module_triggers, Actions, Triggers
from project.model import Embedding

uid_id = uuid.uuid4()
chunk_id = uuid.uuid4()
mod_id = "314d1d7c-66ed-41ca-bd2f-224659855727"

embedding = [round(random.uniform(-1, 1), 2) for _ in range(384)]


actions_create_data = (
    str(uid_id),
    str(mod_id),
    "get_user_profile",
    "Get User Profile",
    "Retrieves user profile information",
    "GET",
    "/api/v1/user/profile",
    '{"user_id": "string"}',
    str(embedding),
)

actions_update_data = (
    str(uid_id),
    str(mod_id),
    "login",
    "User Login",
    "Authenticates a user and returns a token",
    "POST",
    "/api/v1/auth/login",
    '{"username": "string", "password": "string"}',
    str(embedding),
)

trigger_create_data = (
    str(uid_id),
    str(mod_id),
    "user_registered",
    "User Registration Trigger",
    "Triggered when a new user registers in the system",
    "user_event",
    '{"type": "object", "properties": {"user_id": {"type": "string"}, "email": {"type": "string"}}}',
    str(embedding),
)

trigger_update_data = (
    str(uid_id),
    str(mod_id),
    "user_registered",
    "Updated User Registration Trigger",
    "Triggered when a new user registers — updated description",
    "user_event",
    '{"type": "object", "properties": {"user_id": {"type": "string"}, "email": {"type": "string"}, "timestamp": {"type": "number"}}}',
    str(embedding),
)

apidocs_create_data = (
    str(uid_id),
    str(mod_id),  # module_id
    "https://api.example.com/docs/v1 ",  # source_url
    "API Documentation for version 1.0...",  # content (Text)
    str(embedding),  # embedding
    str(chunk_id),  # chunk_id
)

apidocs_update_data = (
    str(uid_id),
    str(mod_id),
    "https://api.example.com/docs/v1 ",
    "Updated API Documentation for version 1.0 with new endpoints...",  # content
    str(embedding),  # embedding
    str(chunk_id),  # chunk_id                       # id — для условия WHERE
)

modules_create_data = (
    str(uid_id),  # id
    "auth_module",  # name
    "Authentication Module",  # label
    "Handles user authentication and permissions",  # description
    "OAuth2",  # auth_type
    "{security,api}",  # categories
    str(embedding),  # embedding
)

modules_update_data = (
    str(uid_id),
    "Updated Auth Module",  # label
    "Updated description with token refresh",
    "Handles user authentication and permissions",  # description
    "JWT",  # auth_type
    "{security,api,new_features}",  # categories
    str(embedding),  # embedding                             # id — для условия WHERE
)


conn_id = str(uuid.uuid4())
trig_id = str(uuid.uuid4())
action_id = str(uuid.uuid4())

actions_create_data_2 = (
    action_id,
    str(mod_id),
    "get_user_profile",
    "Get User Profile",
    "Retrieves user profile information",
    "GET",
    "/api/v1/user/profile",
    '{"user_id": "string"}',
    str(embedding),
)

trigger_create_data_2 = (
    trig_id,
    str(mod_id),
    "user_registered",
    "User Registration Trigger",
    "Triggered when a new user registers in the system",
    "user_event",
    '{"type": "object", "properties": {"user_id": {"type": "string"}, "email": {"type": "string"}}}',
    str(embedding),
)

connection_create_data = (
    conn_id,  # id
    trig_id,  # trigger_id
    action_id,  # action_id
    '{"user_id": "{{trigger.user_id}}", "action_type": "welcome_email"}',  # mapping
)

connection_update_data = (
    conn_id,
    trig_id,  # trigger_id
    action_id,  # new action_id
    '{"user_id": "{{trigger.user_id}}", "action_type": "send_welcome_sms"}',  # new mapping
)


@pytest.fixture(name="crud_fixture")
def crud_fixture():
    return crud()


@pytest.fixture(name="embeddings")
def embeddings():
    """Fixture to create an instance of the Embeddings class."""
    return Embedding()


def test_connect_db(crud_fixture):
    assert isinstance(get_engine(), Engine)


def test_connect_modula():
    assert isinstance(get_enginge_modula(), Engine)


def test_table_actions_crud(crud_fixture):
    """
    Тестируем пайплайн crud запросов к Actions
    """

    crud_fixture.create_actions(actions_create_data)
    result = crud_fixture.read_actions()
    print("create action:", result)

    crud_fixture.update_actions(actions_update_data)
    result = crud_fixture.read_actions()
    print("update action: ", result)

    crud_fixture.delete_actions(data={"id": actions_update_data[0]})
    result = crud_fixture.read_actions()
    print("delete action: ", result)


def test_table_triggers_crud(crud_fixture):
    """
    Тестируем пайплайн crud запросов к Triggers
    """

    crud_fixture.create_triggers(trigger_create_data)
    result = crud_fixture.read_triggers()
    print("create action:", result)

    crud_fixture.update_triggers(trigger_update_data)
    result = crud_fixture.read_triggers()
    print("update action: ", result)

    crud_fixture.delete_triggers(data={"id": trigger_update_data[0]})
    result = crud_fixture.read_triggers()
    print("delete action: ", result)


def test_table_apidocs_crud(crud_fixture):
    """
    Тестируем пайплайн crud запросов к ApiDocs
    """

    crud_fixture.create_apidocs(apidocs_create_data)
    result = crud_fixture.read_apidocs()
    print("create action:", result)

    crud_fixture.update_apidocs(apidocs_update_data)
    result = crud_fixture.read_apidocs()
    print("update action: ", result)

    crud_fixture.delete_apidocs(data={"id": apidocs_update_data[0]})
    result = crud_fixture.read_apidocs()
    print("delete action: ", result)


def test_table_modules_crud(crud_fixture):
    """
    Тестируем пайплайн crud запросов к Modules
    """

    # crud_fixture.create_modules(modules_create_data)
    result = crud_fixture.read_modules()
    print("create action:", result)

    # crud_fixture.update_modules(modules_update_data)
    # result = crud_fixture.read_modules()
    # print("update action: ", result)

    # crud_fixture.delete_modules(data={"id": modules_update_data[0]})
    # result = crud_fixture.read_modules()
    # print("delete action: ", result)


def test_table_connections_crud(crud_fixture):
    """
    Тестируем пайплайн crud запросов к Connections
    """

    crud_fixture.create_triggers(trigger_create_data_2)
    result = crud_fixture.read_triggers()
    print("create action:", result)

    crud_fixture.create_actions(actions_create_data_2)
    result = crud_fixture.read_actions()
    print("create action:", result)

    crud_fixture.create_connections(connection_create_data)
    result = crud_fixture.read_connections()
    print("create action:", result)

    crud_fixture.update_connections(connection_update_data)
    result = crud_fixture.read_connections()
    print("update action: ", result)

    crud_fixture.delete_connections(data={"id": connection_update_data[0]})
    result = crud_fixture.read_connections()
    print("delete action: ", result)

    crud_fixture.delete_actions(data={"id": actions_create_data_2[0]})
    result = crud_fixture.read_actions()
    print("delete action: ", result)

    crud_fixture.delete_triggers(data={"id": trigger_create_data_2[0]})
    result = crud_fixture.read_triggers()
    print("delete action: ", result)


def test_table_modules_triggers_crud(crud_fixture, embeddings):
    result = crud_fixture.read_module_triggers()
    module_triggers= [Module_triggers.repr_dataframe(vals) for vals in result]

    for idx, trigger in enumerate(module_triggers):
        trigger['embedding'] = str(embeddings.to_embeddings(str(result[idx])))

    insertable_triggers = [Triggers.sorted(_action) for _action in module_triggers]

    def to_null(val):
        if val is None:
            return 'Null'
        else:
            return val
        
    for trigger in insertable_triggers:
        crud_fixture.create_triggers(tuple(map(to_null, trigger)))


def test_table_modules_actions_crud(crud_fixture, embeddings):
    result = crud_fixture.read_module_action()
    module_actions = [Module_action.repr_dataframe(vals) for vals in result]

    for idx, action in enumerate(module_actions):
        action["embedding"] = str(Embedding().to_embeddings(str(result[idx])))

    insertable_actions = [Actions.sorted(_action) for _action in module_actions]

    def to_null(val):
        if val is None:
            return "Null"
        else:
            return val

    for action in insertable_actions:
        crud_fixture.create_actions(tuple(map(to_null, action)))

