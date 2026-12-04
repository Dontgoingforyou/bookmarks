import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_pages_send_report_only_csp(client):
    response = client.get(reverse('login'))

    policy = response.headers['Content-Security-Policy-Report-Only']
    assert policy.startswith("default-src 'self'")
    assert 'Content-Security-Policy' not in response.headers
