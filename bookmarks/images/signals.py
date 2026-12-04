from django.db.models.signals import m2m_changed
from django.dispatch import receiver

from .models import Image


@receiver(m2m_changed, sender=Image.users_like.through)
def users_like_changed(sender, instance, action, **kwargs):
    """Пересчёт после записи связи. Обратная сторона M2M — не изображение."""
    if action not in {'post_add', 'post_remove', 'post_clear'}:
        return
    if not isinstance(instance, Image):
        return
    instance.total_likes = instance.users_like.count()
    instance.save(update_fields=['total_likes'])
