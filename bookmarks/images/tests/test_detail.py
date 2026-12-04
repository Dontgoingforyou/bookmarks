import pytest
from django.contrib.auth import get_user_model

from tests.support import save_image


@pytest.mark.django_db
def test_detail_counts_one_view_per_visitor(client, fake_redis):
    author = get_user_model().objects.create_user('author', password='secret-pass-1')
    image = save_image(author, 'Цветок')
    url = image.get_absolute_url()

    first = client.get(url, REMOTE_ADDR='203.0.113.10')
    repeat = client.get(url, REMOTE_ADDR='203.0.113.10')
    other = client.get(url, REMOTE_ADDR='203.0.113.11')

    assert first.status_code == 200
    assert '1 просмотр' in first.content.decode()
    assert '1 просмотр' in repeat.content.decode()
    assert '2 просмотра' in other.content.decode()
    assert fake_redis.values[f'image:{image.id}:views'] == 2
    assert fake_redis.zsets['image_ranking'][str(image.id)] == 2


@pytest.mark.django_db
def test_detail_counts_one_view_per_account(client, fake_redis):
    author = get_user_model().objects.create_user('author', password='secret-pass-1')
    viewer = get_user_model().objects.create_user('viewer', password='secret-pass-1')
    image = save_image(author, 'Цветок')
    client.force_login(viewer)

    first = client.get(image.get_absolute_url(), REMOTE_ADDR='203.0.113.10')
    other_address = client.get(image.get_absolute_url(), REMOTE_ADDR='203.0.113.11')

    assert '1 просмотр' in first.content.decode()
    assert '1 просмотр' in other_address.content.decode()
    assert fake_redis.values[f'image:{image.id}:views'] == 1


@pytest.mark.django_db
def test_detail_does_not_count_the_authors_view(client, fake_redis):
    author = get_user_model().objects.create_user('author', password='secret-pass-1')
    viewer = get_user_model().objects.create_user('viewer', password='secret-pass-1')
    image = save_image(author, 'Цветок')
    url = image.get_absolute_url()
    client.force_login(viewer)
    seen = client.get(url, REMOTE_ADDR='203.0.113.10')

    client.force_login(author)
    own = client.get(url, REMOTE_ADDR='203.0.113.20')
    client.logout()
    logged_out = client.get(url, REMOTE_ADDR='203.0.113.20')

    assert '1 просмотр' in seen.content.decode()
    assert '1 просмотр' in own.content.decode()
    assert '1 просмотр' in logged_out.content.decode()
    assert fake_redis.values[f'image:{image.id}:views'] == 1


@pytest.mark.django_db
def test_detail_shows_whether_the_visitor_liked_the_image(client, fake_redis):
    viewer = get_user_model().objects.create_user('viewer', password='secret-pass-1')
    image = save_image(viewer, 'Цветок')
    image.users_like.add(viewer)
    client.force_login(viewer)

    response = client.get(image.get_absolute_url())

    assert 'Убрать лайк' in response.content.decode()
    assert image.image.url in response.content.decode()


@pytest.mark.django_db
def test_detail_folds_extra_likes_into_a_count(client, fake_redis):
    author = get_user_model().objects.create_user('author', password='secret-pass-1')
    image = save_image(author, 'Цветок')
    for name in ('one', 'two', 'three', 'four'):
        person = get_user_model().objects.create_user(name, password='secret-pass-1')
        image.users_like.add(person)

    page = client.get(image.get_absolute_url()).content.decode()

    assert page.count('class="image-like"') == 4
    assert '+1' in page
