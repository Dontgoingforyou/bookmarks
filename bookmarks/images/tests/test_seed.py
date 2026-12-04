import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command

from actions.models import Action
from images.models import Image


@pytest.mark.django_db
def test_seed_can_run_twice_without_duplicates(fake_redis):
    call_command('seed')
    call_command('seed')

    anna = get_user_model().objects.get(username='demo-anna')
    mountains = Image.objects.get(user=anna, title='Горы')

    assert anna.first_name == 'Анна'
    assert anna.check_password('demo-pass-1')
    assert anna.images_created.count() == 2
    assert mountains.total_likes == 2
    assert Action.objects.filter(user=anna, verb='добавил(а) изображение').count() == 2
    assert fake_redis.zsets['image_ranking'][str(mountains.id)] == 12
