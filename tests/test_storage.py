import pytest
from storage import ReportStore

@pytest.fixture
def store(tmp_path):
    return ReportStore(tmp_path / 'test.db')

def create(store):
    return store.create('Classroom','Furniture','Broken chair in room 204')

def test_create(store):
    rid = create(store)
    assert store.get(rid)['status'] == 'New'
    assert store.get(rid)['description'] == 'Broken chair in room 204'

def test_unique_ten_reports(store):
    ids = [create(store) for _ in range(10)]
    assert len(set(ids)) == len(store.all()) == 10

@pytest.mark.parametrize('location,category,description', [('', 'Furniture','Broken chair'), ('Classroom','','Broken chair'), ('Classroom','Furniture','   '), ('Classroom','Furniture','a'*501)])
def test_invalid(store,location,category,description):
    with pytest.raises(ValueError):
        store.create(location,category,description)
    assert store.all() == []

def test_workflow(store):
    rid = create(store)
    assert store.advance(rid,'New')
    assert store.get(rid)['status'] == 'In Progress'
    assert store.advance(rid,'In Progress')
    assert store.get(rid)['status'] == 'Resolved'

def test_stale_and_resolved(store):
    rid = create(store)
    assert store.advance(rid,'New')
    assert not store.advance(rid,'New')
    assert store.advance(rid,'In Progress')
    assert not store.advance(rid,'Resolved')

def test_unknown(store):
    assert store.get('FAC-UNKNOWN') is None
    assert not store.advance('FAC-UNKNOWN','New')

def test_persistence(store):
    rid = create(store)
    assert ReportStore(store.path).get(rid) == store.get(rid)

def test_case_insensitive_lookup(store):
    rid = create(store)
    assert store.get(rid.lower())['id'] == rid
