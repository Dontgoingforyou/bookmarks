import pytest


@pytest.fixture(autouse=True)
def media_root(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path


@pytest.fixture(autouse=True)
def test_hosts(settings):
    settings.ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'bookmarks.test', 'testserver']


@pytest.fixture
def fake_redis(monkeypatch):
    from tests.support import FakeRedis

    redis = FakeRedis()
    monkeypatch.setattr('images.utils.r', redis)
    monkeypatch.setattr('images.views.r', redis)
    return redis
