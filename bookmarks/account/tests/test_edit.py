import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from account.models import Profile


@pytest.fixture
def user(db):
    account = get_user_model().objects.create_user(
        'viewer',
        email='viewer@example.com',
        password='secret-pass-1',
        first_name='Старое',
    )
    Profile.objects.create(user=account)
    return account


@pytest.mark.django_db
def test_edit_form_shows_current_name(client, user):
    client.force_login(user)

    response = client.get(reverse('edit'))

    assert response.status_code == 200
    assert 'Старое' in response.content.decode()


@pytest.mark.django_db
def test_edit_saves_name_and_birth_date(client, user):
    client.force_login(user)

    response = client.post(reverse('edit'), {
        'first_name': 'Михаил',
        'last_name': 'Михайлусов',
        'email': 'viewer@example.com',
        'date_of_birth': '2000-01-02',
    })

    assert response.status_code == 200
    assert 'Профиль успешно обновлен' in response.content.decode()
    user.refresh_from_db()
    user.profile.refresh_from_db()
    assert user.first_name == 'Михаил'
    assert user.last_name == 'Михайлусов'
    assert str(user.profile.date_of_birth) == '2000-01-02'


@pytest.mark.django_db
def test_edit_rejects_another_users_email(client, user):
    get_user_model().objects.create_user('other', email='other@example.com', password='secret-pass-1')
    client.force_login(user)

    response = client.post(reverse('edit'), {
        'first_name': 'Чужой',
        'last_name': '',
        'email': 'other@example.com',
        'date_of_birth': '',
    })

    assert response.status_code == 200
    assert 'Пользователь с таким email уже зарегистрирован.' in response.content.decode()
    user.refresh_from_db()
    assert user.first_name == 'Старое'
    assert user.email == 'viewer@example.com'
