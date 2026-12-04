import pytest
from django.contrib.auth import get_user_model

from tests.support import save_image


@pytest.mark.django_db
def test_detail_counts_views_in_the_fake_redis(client, fake_redis):
    author = get_user_model().objects.create_user('author', password='secret-pass-1')
    viewer = get_user_model().objects.create_user('viewer', password='secret-pass-1')
    image = save_image(author, 'Цветок')
    image.users_like.add(viewer)

    first = client.get(image.get_absolute_url())
    second = client.get(image.get_absolute_url())
    image.refresh_from_db()

    assert first.status_code == 200
    assert '1 просмотр' in first.content.decode()
    assert '2 просмотра' in second.content.decode()
    assert image.total_likes == 1
    assert fake_redis.values[f'image:{image.id}:views'] == 2
    assert fake_redis.zsets['image_ranking'][str(image.id)] == 2


@pytest.mark.django_db
def test_detail_shows_whether_the_visitor_liked_the_image(client, fake_redis):
    viewer = get_user_model().objects.create_user('viewer', password='secret-pass-1')
    image = save_image(viewer, 'Цветок')
    image.users_like.add(viewer)
    client.force_login(viewer)

    response = client.get(image.get_absolute_url())

    assert 'Убрать лайк' in response.content.decode()
