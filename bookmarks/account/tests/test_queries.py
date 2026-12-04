import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from account.models import Profile


def _query_count(client):
    with CaptureQueriesContext(connection) as captured:
        response = client.get(reverse('user_list'), HTTP_HOST='localhost')
    assert response.status_code == 200
    return len(captured)


@pytest.mark.django_db
def test_user_list_queries_do_not_grow(client):
    user_model = Profile._meta.get_field('user').related_model
    viewer = user_model.objects.create_user('viewer', password='viewer-pass')
    Profile.objects.create(user=viewer)
    client.force_login(viewer)

    person = user_model.objects.create_user('one', password='person-pass')
    Profile.objects.create(user=person)
    one_user = _query_count(client)
    for name in ('two', 'three'):
        person = user_model.objects.create_user(name, password='person-pass')
        Profile.objects.create(user=person)
    three_users = _query_count(client)

    assert one_user == three_users
