import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from account.models import Profile
from actions.utils import create_action
from tests.support import save_image


@pytest.mark.django_db
def test_admin_lists_actions_images_and_profiles(client):
    admin = get_user_model().objects.create_superuser('admin', 'admin@example.com', 'secret-pass-1')
    author = get_user_model().objects.create_user('author', password='secret-pass-1')
    Profile.objects.create(user=author)
    image = save_image(author, 'Цветок')
    create_action(author, 'добавил(а) изображение', image)
    create_action(author, 'создал(а) аккаунт')
    client.force_login(admin)

    actions = client.get(reverse('admin:actions_action_changelist'), {'q': 'author'})
    images = client.get(reverse('admin:images_image_changelist'), {'q': 'Цветок'})
    profiles = client.get(reverse('admin:account_profile_changelist'))

    assert actions.status_code == 200
    assert 'добавил(а) изображение' in actions.content.decode()
    assert images.status_code == 200
    assert 'Цветок' in images.content.decode()
    assert profiles.status_code == 200
    assert 'author' in profiles.content.decode()
