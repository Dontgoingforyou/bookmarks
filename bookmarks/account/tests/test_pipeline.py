import pytest
from django.contrib.auth import get_user_model

from account.models import Profile
from account.pipeline import create_profile


@pytest.mark.django_db
def test_social_pipeline_creates_one_profile():
    user = get_user_model().objects.create_user('viewer', password='secret-pass-1')

    create_profile(user)
    create_profile(user)
    create_profile(None)

    assert Profile.objects.filter(user=user).count() == 1
