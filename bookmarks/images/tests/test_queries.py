import io

import pytest
from django.core.files.base import ContentFile
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from PIL import Image as PilImage

from django.contrib.auth import get_user_model

from account.models import Profile
from actions.utils import create_action
from images.models import Image


def _png():
    buffer = io.BytesIO()
    PilImage.new('RGB', (8, 8), 'red').save(buffer, format='PNG')
    return ContentFile(buffer.getvalue())


def _save_image(user, title):
    image = Image(user=user, title=title, url='https://example.com/a.png')
    image.image.save(f'{title}.png', _png(), save=True)
    return image


def _open(client, url_name):
    response = client.get(reverse(url_name), HTTP_HOST='localhost')
    assert response.status_code == 200


def _query_count(client, url_name):
    with CaptureQueriesContext(connection) as captured:
        _open(client, url_name)
    return len(captured)


@pytest.fixture
def media_root(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path


@pytest.mark.django_db
def test_image_list_queries_do_not_grow(client, media_root):
    user = get_user_model().objects.create_user('viewer', password='viewer-pass')
    client.force_login(user)
    _save_image(user, 'one')
    _open(client, 'images:list')
    one_image = _query_count(client, 'images:list')
    _save_image(user, 'two')
    _save_image(user, 'three')
    _open(client, 'images:list')
    three_images = _query_count(client, 'images:list')

    assert one_image == three_images


@pytest.mark.django_db
def test_dashboard_queries_do_not_grow(client, media_root):
    user_model = get_user_model()
    user = user_model.objects.create_user('viewer', password='viewer-pass')
    author = user_model.objects.create_user('author', password='author-pass')
    Profile.objects.create(user=author)
    client.force_login(user)
    image = _save_image(author, 'one')
    create_action(author, 'добавил(а) изображение', image)
    _open(client, 'dashboard')
    one_action = _query_count(client, 'dashboard')
    for title in ('two', 'three'):
        image = _save_image(author, title)
        create_action(author, 'добавил(а) изображение', image)
    _open(client, 'dashboard')
    three_actions = _query_count(client, 'dashboard')

    assert one_action == three_actions
