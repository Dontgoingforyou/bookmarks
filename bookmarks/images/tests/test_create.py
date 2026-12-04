import pytest
import requests
from django.contrib.auth import get_user_model
from django.urls import reverse

from actions.models import Action
from images.models import Image
from tests.support import Download, png_bytes


@pytest.fixture
def user(db):
    return get_user_model().objects.create_user('viewer', password='secret-pass-1')


def _post(client, url='https://example.com/a.png?size=1', title='Цветок'):
    return client.post(reverse('images:create'), {
        'title': title,
        'url': url,
        'description': 'какой то цветок',
    })


@pytest.mark.django_db
def test_create_saves_image_and_action(client, user, monkeypatch):
    seen = {}

    def fake_get(url, timeout, headers):
        seen['url'] = url
        seen['timeout'] = timeout
        seen['agent'] = headers['User-Agent']
        return Download(png_bytes())

    monkeypatch.setattr('images.forms.requests.get', fake_get)
    client.force_login(user)

    response = _post(client)
    image = Image.objects.get()

    assert response.status_code == 302
    assert response.url == image.get_absolute_url()
    assert image.user == user
    assert image.slug == 'image'
    assert image.title == 'Цветок'
    assert image.image.read().startswith(b'\x89PNG')
    assert seen == {
        'url': 'https://example.com/a.png?size=1',
        'timeout': 15,
        'agent': 'mysocialsite/1.0 (local bookmarks)',
    }
    assert Action.objects.filter(user=user, verb='добавил(а) изображение', target_id=image.id).exists()


@pytest.mark.django_db
def test_create_rejects_bad_extension_without_download(client, user, monkeypatch):
    def fake_get(*args, **kwargs):
        raise AssertionError('скачивание не нужно')

    monkeypatch.setattr('images.forms.requests.get', fake_get)
    client.force_login(user)

    response = _post(client, url='https://example.com/note.txt')

    assert response.status_code == 200
    assert 'Неверное расширение файла' in response.content.decode()
    assert not Image.objects.exists()


@pytest.mark.django_db
@pytest.mark.parametrize('download', [
    pytest.param(requests.ConnectionError('нет сети'), id='network'),
    pytest.param(Download(b'<html></html>', content_type='text/html'), id='html'),
])
def test_create_rejects_failed_download(client, user, monkeypatch, download):
    def fake_get(*args, **kwargs):
        if isinstance(download, Exception):
            raise download
        return download

    monkeypatch.setattr('images.forms.requests.get', fake_get)
    client.force_login(user)

    response = _post(client)
    page = response.content.decode()

    assert response.status_code == 200
    assert 'Ошибка при добавлении изображения' in page
    assert not Image.objects.exists()


@pytest.mark.django_db
def test_create_form_keeps_bookmarklet_url(client, user):
    client.force_login(user)

    response = client.get(reverse('images:create'), {'url': 'https://example.com/a.png', 'title': 'Цветок'})

    assert response.status_code == 200
    assert 'https://example.com/a.png' in response.content.decode()
