import io

from django.core.files.base import ContentFile
from PIL import Image as PilImage

from images.models import Image


def png_bytes():
    buffer = io.BytesIO()
    PilImage.new('RGB', (8, 8), 'red').save(buffer, format='PNG')
    return buffer.getvalue()


def save_image(user, title, url='https://example.com/a.png'):
    image = Image(user=user, title=title, url=url)
    image.image.save(f'{title}.png', ContentFile(png_bytes()), save=True)
    return image


class FakeRedis:
    def __init__(self):
        self.values = {}
        self.zsets = {}

    def incr(self, key):
        self.values[key] = int(self.values.get(key, 0)) + 1
        return self.values[key]

    def get(self, key):
        return self.values.get(key)

    def set(self, key, value, nx=False, ex=None):
        if nx and key in self.values:
            return None
        self.values[key] = value
        return True

    def zincrby(self, name, amount, member):
        scores = self.zsets.setdefault(name, {})
        scores[str(member)] = scores.get(str(member), 0) + amount
        return scores[str(member)]

    def zscore(self, name, member):
        return self.zsets.get(name, {}).get(str(member))

    def zrange(self, name, start, end, desc=False):
        scores = self.zsets.get(name, {})
        ordered = sorted(scores, key=lambda member: scores[member], reverse=desc)
        stop = None if end == -1 else end + 1
        return ordered[start:stop]


class Download:
    def __init__(self, content, content_type='image/png', status_error=None):
        self.content = content
        self.headers = {'Content-Type': content_type}
        self.status_error = status_error

    def raise_for_status(self):
        if self.status_error:
            raise self.status_error
