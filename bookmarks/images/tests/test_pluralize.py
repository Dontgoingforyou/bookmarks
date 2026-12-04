import pytest
from django.template import Context, Template


def _render(number, variants):
    template = Template('{% load russian_pluralize %}{{ number|russian_pluralize:variants }}')
    return template.render(Context({'number': number, 'variants': variants}))


@pytest.mark.parametrize('number,ending', [
    (1, ''),
    (21, ''),
    (2, 'а'),
    (4, 'а'),
    (5, 'ов'),
    (11, 'ов'),
    (12, 'ов'),
    (111, 'ов'),
])
def test_like_endings(number, ending):
    assert _render(number, ',а,ов') == ending


@pytest.mark.parametrize('number,word', [
    (1, 'подписка'),
    (2, 'подписки'),
    (5, 'подписок'),
])
def test_subscription_words(number, word):
    assert _render(number, 'подписка,подписки,подписок') == word
