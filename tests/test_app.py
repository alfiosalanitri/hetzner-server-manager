import pytest
from types import SimpleNamespace
from unittest.mock import patch, MagicMock
from app import app, get_hcloud_client
from models import Project
from flask import url_for

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False  # Disable CSRF
    app.config['SESSION_COOKIE_SECURE'] = False  # The test client uses plain HTTP
    with app.test_client() as client:
        yield client

class FakeProject:
    id = 1
    name = "TestProject"
    encrypted_api_token = b"encryptedtoken"

def make_server(id, name):
    """Build a server with the hcloud fields used by project.html."""
    return SimpleNamespace(
        id=id,
        name=name,
        status="running",
        public_net=SimpleNamespace(ipv4=SimpleNamespace(ip="192.0.2.1")),
        server_type=SimpleNamespace(
            name="cx22",
            cores=2,
            memory=4,
            disk=40,
            prices=[SimpleNamespace(price_monthly=SimpleNamespace(gross="4.50"))],
        ),
        outgoing_traffic=0,
        included_traffic=0,
    )

# Mock client Hetzner
class FakeHetznerClient:
    class servers:
        @staticmethod
        def get_all():
            return [
                make_server(1, "alpha"),
                make_server(2, "beta"),
            ]
        @staticmethod
        def get_by_id(server_id):
            fake_server = MagicMock()
            fake_server.name = f"server-{server_id}"
            fake_server.power_on = MagicMock()
            fake_server.shutdown = MagicMock()
            fake_server.reboot = MagicMock()
            return fake_server

@patch('app.decrypt_token', return_value="fake_token")
@patch('app.db.session.get', return_value=FakeProject())
def test_get_hcloud_client(mock_db_get, mock_decrypt):
    client = get_hcloud_client(1)
    assert client is not None
    mock_decrypt.assert_called_once()

@patch('app.get_hcloud_client', return_value=FakeHetznerClient())
@patch('app.db.session.get', return_value=FakeProject())
def test_project_route_with_servers(mock_db_get, mock_client, client):
    response = client.get('/project/1')
    assert response.status_code == 200
    data = response.get_data(as_text=True)
    assert "alpha" in data
    assert "beta" in data

@patch('app.get_hcloud_client', return_value=FakeHetznerClient())
@patch('app.db.session.get', return_value=FakeProject())
def test_server_action_poweron(mock_db_get, mock_client, client):
    response = client.post('/project/1/server/1/poweron', follow_redirects=True)
    assert response.status_code == 200
    assert "is starting" in response.get_data(as_text=True)

@patch('app.get_hcloud_client', return_value=None)
@patch('app.db.session.get', return_value=FakeProject())
def test_server_action_invalid_client(mock_db_get, mock_client, client):
    response = client.post('/project/1/server/1/poweron', follow_redirects=True)
    assert b"Could not perform action" in response.data
