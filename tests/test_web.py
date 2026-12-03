import re
import pytest
pytest.importorskip('flask')
from app import create_app

@pytest.fixture
def client(tmp_path):
    app = create_app({'TESTING':True,'DATABASE':tmp_path/'web.db','SECRET_KEY':'test-key','STAFF_PASSWORD':'test-pass'})
    return app.test_client()

def token(client, path='/'):
    page = client.get(path).get_data(as_text=True)
    return re.search(r'name="csrf" value="([^"]+)"',page).group(1)

def submit(client):
    response = client.post('/',data={'csrf':token(client),'location':'Classroom','category':'Furniture','description':'Broken chair in room 204'})
    assert response.status_code == 302
    return re.search(r'id=(FAC-[A-F0-9]+)',response.location).group(1)

def login(client):
    return client.post('/login',data={'csrf':token(client,'/login'),'username':'staff','password':'test-pass'})

def test_full_flow(client):
    rid = submit(client)
    assert client.get('/dashboard').status_code == 302
    assert login(client).status_code == 302
    assert client.get('/api/reports').json[0]['id'] == rid
    for old,new in [('New','In Progress'),('In Progress','Resolved')]:
        assert client.post('/status/'+rid,data={'csrf':token(client,'/dashboard'),'expected':old}).status_code == 302
        assert client.get('/api/reports').json[0]['status'] == new
        assert new in client.get('/track?id='+rid).get_data(as_text=True)

def test_protection(client):
    rid = submit(client)
    assert client.post('/status/'+rid,data={'csrf':token(client),'expected':'New'}).status_code == 302
    assert client.post('/',data={}).status_code == 400
    assert client.post('/login',data={'csrf':token(client,'/login'),'username':'staff','password':'wrong'}).status_code == 401

def test_invalid_submission(client):
    assert client.post('/',data={'csrf':token(client),'location':'','category':'','description':''}).status_code == 400
