import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from account.models import Profile
from actions.models import Action


def _post(client, **overrides):
    data = {
        'username': 'newuser',
        'first_name': 'Новый',
        'email': 'new@example.com',
        'password': 'secret-pass-1',
        'password2': 'secret-pass-1',
    }
    data.update(overrides)
    return client.post(reverse('register'), data)


@pytest.mark.django_db
def test_register_form_is_shown(client):
    response = client.get(reverse('register'))

    assert response.status_code == 200
    assert 'Зарегистрироваться' in response.content.decode()


@pytest.mark.django_db
def test_register_creates_user_profile_and_action(client):
    response = _post(client)

    assert response.status_code == 200
    assert 'Вы успешно зарегистрировались' in response.content.decode()
    user = get_user_model().objects.get(username='newuser')
    assert user.check_password('secret-pass-1')
    assert Profile.objects.filter(user=user).exists()
    assert Action.objects.filter(user=user, verb='создал(а) аккаунт').exists()


@pytest.mark.django_db
def test_register_rejects_different_passwords(client):
    response = _post(client, password2='other-pass-1')

    assert response.status_code == 200
    assert 'Пароли не совпадают.' in response.content.decode()
    assert not get_user_model().objects.filter(username='newuser').exists()


@pytest.mark.django_db
def test_register_rejects_taken_email(client):
    get_user_model().objects.create_user('taken', email='new@example.com', password='secret-pass-1')

    response = _post(client)

    assert response.status_code == 200
    assert 'Пользователь с таким email уже зарегистрирован.' in response.content.decode()
    assert not get_user_model().objects.filter(username='newuser').exists()
