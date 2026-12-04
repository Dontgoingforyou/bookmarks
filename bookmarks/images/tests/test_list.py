import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from tests.support import save_image


@pytest.mark.django_db
def test_list_shows_title_and_stops_scroll_past_the_end(client):
    user = get_user_model().objects.create_user('viewer', password='secret-pass-1')
    save_image(user, 'Цветок')
    client.force_login(user)

    page = client.get(reverse('images:list'))
    cards = client.get(reverse('images:list'), {'images_only': 1, 'page': 1})
    empty = client.get(reverse('images:list'), {'images_only': 1, 'page': 2})
    broken_page = client.get(reverse('images:list'), {'page': 'abc'})
    last_page = client.get(reverse('images:list'), {'page': 99})

    assert 'Цветок' in page.content.decode()
    assert 'Пока нет изображений' not in page.content.decode()
    assert cards.content.decode().lstrip().startswith('<article')
    assert '<h1>' not in cards.content.decode()
    assert empty.content == b''
    assert 'Цветок' in broken_page.content.decode()
    assert 'Цветок' in last_page.content.decode()


@pytest.mark.django_db
def test_empty_list_says_there_are_no_images(client):
    user = get_user_model().objects.create_user('viewer', password='secret-pass-1')
    client.force_login(user)

    response = client.get(reverse('images:list'))

    assert 'Пока нет изображений' in response.content.decode()
