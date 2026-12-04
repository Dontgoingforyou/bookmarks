import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from account.authenticate import EmailAuthBackend


@pytest.mark.django_db
def test_login_accepts_email_and_rejects_wrong_password(client):
    get_user_model().objects.create_user('viewer', email='viewer@example.com', password='secret-pass-1')

    wrong = client.post(reverse('login'), {'username': 'viewer@example.com', 'password': 'wrong-pass-1'})
    right = client.post(reverse('login'), {'username': 'viewer@example.com', 'password': 'secret-pass-1'})

    assert wrong.status_code == 200
    assert 'viewer' not in wrong.wsgi_request.user.username
    assert right.status_code == 302
    assert right.wsgi_request.user.username == 'viewer'
    page = client.get(reverse('dashboard'))
    assert page.status_code == 200


@pytest.mark.django_db
def test_shared_email_does_not_authenticate(client):
    user_model = get_user_model()
    user_model.objects.create_user('one', email='same@example.com', password='secret-pass-1')- Карточку изображения открывать только с подменённым клиентом Redis. Рабочий счётчик не увеличивать.
- Список не делает запрос на каждую строку: число SQL при одной записи и при трёх совпадает.
- Порог покрытия — 90% кода приложений в `bookmarks`, кроме миграций, тестов и точек входа. Прогон ниже порога не проходит.

@pytest.mark.django_db
def test_deleted_user_is_not_restored_from_session():
    user = get_user_model().objects.create_user('viewer', email='viewer@example.com', password='secret-pass-1')
    backend = EmailAuthBackend()
    found = backend.get_user(user.id)
    user.delete()

    assert found.username == 'viewer'
    assert backend.get_user(found.id) is None
    assert backend.authenticate(None, username='missing@example.com', password='secret-pass-1') is None
