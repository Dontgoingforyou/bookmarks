import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from tests.support import save_image


@pytest.mark.django_db
def test_ranking_follows_redis_order(client, fake_redis):
    user = get_user_model().objects.create_user('viewer', password='secret-pass-1')
    first = save_image(user, 'Первый')
    second = save_image(user, 'Второй')
    fake_redis.zsets['image_ranking'] = {str(first.id): 1, str(second.id): 5}
    client.force_login(user)

    response = client.get(reverse('images:ranking'))
    page = response.content.decode()

    assert response.status_code == 200
    assert page.index('Второй') < page.index('Первый')


@pytest.mark.django_db
def test_ranking_is_empty_without_views(client, fake_redis):
    user = get_user_model().objects.create_user('viewer', password='secret-pass-1')
    save_image(user, 'Цветок')
    client.force_login(user)

    response = client.get(reverse('images:ranking'))

    assert response.status_code == 200
    assert 'Цветок' not in response.content.decode()
    assert 'Лучшие изображения' in response.content.decode()
