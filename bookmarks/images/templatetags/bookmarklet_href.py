import re
from pathlib import Path

from django import template
from django.contrib.staticfiles import finders

register = template.Library()


@register.simple_tag
def bookmarklet_href():
    """Ссылка javascript: с самим скриптом: чужая страница не загрузит внешний файл."""
    source = Path(finders.find('js/bookmarklet.js')).read_text(encoding='utf-8')
    compact = re.sub(r'\s+', ' ', source).strip()
    return 'javascript:(function(){' + compact + '})();'
