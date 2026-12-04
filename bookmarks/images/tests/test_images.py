import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse


@pytest.fixture
def user(db):
    return get_user_model().objects.create_user('viewer', password='viewer-pass')


@pytest.mark.django_db
@pytest.mark.parametrize('url_name', ['images:list', 'images:ranking'])
def test_pages_require_login(client, url_name):
    response = client.get(reverse(url_name), HTTP_HOST='localhost')

    assert response.status_code == 302
    assert response.url.startswith('/account/login/')


@pytest.mark.django_db
def test_list_renders_heading(client, user):
    client.force_login(user)

    response = client.get(reverse('images:list'), HTTP_HOST='localhost')

    assert response.status_code == 200
    assert 'Изображения' in response.content.decode()
    assert response.content.decode().count(reverse('images:create')) == 1
