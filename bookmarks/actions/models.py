from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models


class Action(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='actions',
        on_delete=models.CASCADE,
        verbose_name='Пользователь'
        )
    verb = models.CharField('Действие', max_length=255)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    target_ct = models.ForeignKey(
        ContentType,
        blank=True,
        null=True,
        related_name='target_obj',
        on_delete=models.CASCADE,
        verbose_name='Тип цели'
        )
    target_id = models.PositiveIntegerField('ID цели', null=True, blank=True)
    target = GenericForeignKey('target_ct', 'target_id')

    class Meta:
        verbose_name = 'Действие'
        verbose_name_plural = 'Действия'
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['target_ct', 'target_id']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user} {self.verb} {self.created_at}'
