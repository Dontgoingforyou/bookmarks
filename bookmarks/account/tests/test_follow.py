import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from account.models import Contact, Profile
from actions.models import Action


def _user(username):
    account = get_user_model().objects.create_user(username, password='secret-pass-1')
    Profile.objects.create(user=account)
    return account


def _follow(client, account, action):
    return client.post(reverse('user_follow'), {'id': account.id, 'action': action})


@pytest.mark.django_db
def test_follow_and_unfollow(client):
    viewer = _user('viewer')
    author = _user('author')
    client.force_login(viewer)

    followed = _follow(client, author, 'follow')
    again = _follow(client, author, 'follow')

    assert followed.json() == {'status': 'ok'}
    assert again.json() == {'status': 'ok'}
    assert Contact.objects.filter(user_from=viewer, user_to=author).count() == 1
    assert Action.objects.filter(user=viewer, verb='подписался(лась) на').count() == 1
    page = client.get(reverse('user_detail', args=[author.username])).content.decode()
    assert 'Отписаться' in page
    assert 'profile-stat-count">1<' in page

    unfollowed = _follow(client, author, 'unfollow')

    assert unfollowed.json() == {'status': 'ok'}
    assert not Contact.objects.filter(user_from=viewer, user_to=author).exists()
    assert Action.objects.filter(user=viewer, verb='подписался(лась) на').count() == 1


@pytest.mark.django_db
def test_follow_rejects_self_and_missing_user(client):
    viewer = _user('viewer')
    client.force_login(viewer)

    self_follow = _follow(client, viewer, 'follow')
    missing = client.post(reverse('user_follow'), {'id': 99999, 'action': 'follow'})
    empty = client.post(reverse('user_follow'), {})

    assert self_follow.json() == {'status': 'error'}
    assert missing.json() == {'status': 'error'}
    assert empty.json() == {'status': 'error'}
    assert not Contact.objects.exists()


@pytest.mark.django_db
def test_follow_get_is_rejected(client):
    viewer = _user('viewer')
    client.force_login(viewer)

    response = client.get(reverse('user_follow'))

    assert response.status_code == 405


@pytest.mark.django_db
def test_own_profile_has_no_follow_button(client):
    viewer = _user('viewer')
    client.force_login(viewer)

    response = client.get(reverse('user_detail', args=[viewer.username]))

    assert response.status_code == 200
    assert 'Подписаться' not in response.content.decode()
    assert 'Отписаться' not in response.content.decode()


@pytest.mark.django_db
def test_inactive_user_is_hidden(client):
    viewer = _user('viewer')
    hidden = _user('hidden')
    hidden.is_active = False
    hidden.save(update_fields=['is_active'])
    client.force_login(viewer)

    listing = client.get(reverse('user_list'))
    detail = client.get(reverse('user_detail', args=['hidden']))

    assert 'href="/account/users/hidden/"' not in listing.content.decode()
    assert detail.status_code == 404
