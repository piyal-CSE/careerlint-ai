import pytest
@pytest.fixture(autouse=True)
def isolate_database(tmp_path,monkeypatch):
 monkeypatch.setenv('CAREERLINT_DB',str(tmp_path/'test-db.sqlite3'))

 monkeypatch.setenv('CAREERLINT_MODE','development')
 monkeypatch.delenv('CAREERLINT_PUBLIC',raising=False)
 monkeypatch.delenv('CAREERLINT_HOSTED_BYOK',raising=False)
