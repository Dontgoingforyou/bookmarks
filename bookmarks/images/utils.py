import redis
from django.conf import settings

r = redis.Redis(host=settings.REDIS_HOST, port=settings.REDIS_PORT, db=settings.REDIS_DB)
VIEW_WINDOW_SECONDS = 24 * 60 * 60


def count_image_view(request, image):
    """Один зритель за сутки. Просмотр автора не считается, его адрес тоже помечается."""
    if _is_author(request, image):
        _mark_seen(image, _user_mark(request.user))
        _mark_seen(image, _ip_mark(request))
        return _stored_views(image)
    if not _mark_seen(image, _viewer_mark(request)):
        return _stored_views(image)
    total_views = r.incr(f'image:{image.id}:views')
    r.zincrby('image_ranking', 1, image.id)
    return total_views


def _is_author(request, image):
    return request.user.is_authenticated and request.user.id == image.user_id


def _viewer_mark(request):
    if request.user.is_authenticated:
        return _user_mark(request.user)
    return _ip_mark(request)


def _user_mark(user):
    return f'user:{user.id}'


def _ip_mark(request):
    address = request.META.get('REMOTE_ADDR') or 'unknown'
    return f'ip:{address}'


def _mark_seen(image, mark):
    """True, только если эта метка за сутки ещё не ставилась."""
    key = f'image:{image.id}:seen:{mark}'
    return r.set(key, 1, nx=True, ex=VIEW_WINDOW_SECONDS) is True


def _stored_views(image):
    raw = r.get(f'image:{image.id}:views')
    if raw is None:
        return 0
    return int(raw)
