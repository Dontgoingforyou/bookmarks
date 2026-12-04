import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from account.models import Contact, Profile
from actions.utils import create_action
from tests.support import save_image


def _user(username):
    account = get_user_model().objects.create_user(username, password='secret-pass-1')
    Profile.objects.create(user=account)
    return account


@pytest.mark.django_db
def test_dashboard_hides_own_actions_and_strangers_when_following(client):
    viewer = _user('viewer')
    author = _user('author')
    stranger = _user('stranger')
    own = save_image(viewer, 'Своё')
    followed = save_image(author, 'Чужое')
    other = save_image(stranger, 'Дальнее')
    create_action(viewer, 'добавил(а) изображение', own)
    create_action(author, 'добавил(а) изображение', followed)
    create_action(stranger, 'добавил(а) изображение', other)
    Contact.objects.create(user_from=viewer, user_to=author)
    client.force_login(viewer)

    response = client.get(reverse('dashboard'))
    page = response.content.decode()

    assert response.status_code == 200
    assert 'Чужое' in page
    assert 'Своё' not in page
    assert 'Дальнее' not in page
    assert 'href="javascript:' in page
    assert 'static/js/bookmarklet.js' not in page
    assert 'js/bookmarklet-page.js' in page
    assert 'Добавить изображение' in page


@pytest.mark.django_db
def test_home_redirects_anonymous_to_login_and_member_to_dashboard(client):
    anonymous = client.get('/', follow=True)
    assert anonymous.redirect_chain[-1][0].startswith('/account/login/')

    viewer = _user('viewer')
    client.force_login(viewer)
    member = client.get('/')

    assert member.status_code == 302
    assert member.url == reverse('dashboard')
