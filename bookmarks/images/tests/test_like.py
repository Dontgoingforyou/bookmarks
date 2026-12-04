from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from actions.models import Action
from tests.support import save_image


def _user(username):
    return get_user_model().objects.create_user(username, password='secret-pass-1')


def _like(client, image, action):
    return client.post(reverse('images:like'), {'id': image.id, 'action': action})


@pytest.mark.django_db
def test_like_and_unlike_keep_one_action_inside_a_minute(client):
    viewer = _user('viewer')
    image = save_image(_user('author'), 'Цветок')
    client.force_login(viewer)

    liked = _like(client, image, 'like')
    repeated = _like(client, image, 'like')
    image.refresh_from_db()

    assert liked.json() == {'status': 'ok'}
    assert repeated.json() == {'status': 'ok'}
    assert image.total_likes == 1
    assert list(image.users_like.all()) == [viewer]
    assert Action.objects.filter(verb='поставил(а) лайк').count() == 1

    unliked = _like(client, image, 'unlike')
    image.refresh_from_db()

    assert unliked.json() == {'status': 'ok'}
    assert image.total_likes == 0
    assert Action.objects.filter(verb='поставил(а) лайк').count() == 1


@pytest.mark.django_db
def test_like_after_a_minute_records_a_new_action(client):
    viewer = _user('viewer')
    image = save_image(_user('author'), 'Цветок')
    client.force_login(viewer)
    _like(client, image, 'like')
    action = Action.objects.get(verb='поставил(а) лайк')
    action.created_at = timezone.now() - timedelta(seconds=61)
    action.save(update_fields=['created_at'])
    _like(client, image, 'unlike')

    again = _like(client, image, 'like')

    assert again.json() == {'status': 'ok'}
    assert Action.objects.filter(verb='поставил(а) лайк').count() == 2


@pytest.mark.django_db
def test_like_reports_missing_image_and_empty_post(client):
    client.force_login(_user('viewer'))

    missing = client.post(reverse('images:like'), {'id': 99999, 'action': 'like'})
    empty = client.post(reverse('images:like'), {})

    assert missing.json() == {'status': 'error'}
    assert empty.json() == {'status': 'error'}
    assert not Action.objects.exists()


@pytest.mark.django_db
def test_like_get_is_rejected(client):
    client.force_login(_user('viewer'))

    response = client.get(reverse('images:like'))

    assert response.status_code == 405
