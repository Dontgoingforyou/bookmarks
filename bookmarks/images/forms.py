import logging

import requests

from django.core.files.base import ContentFile
from django.utils.text import slugify
from django import forms
from .models import Image

logger = logging.getLogger(__name__)


class ImageCreateForm(forms.ModelForm):
    class Meta:
        model = Image
        fields = ['title', 'url', 'description']
        widgets = {
            'url': forms.URLInput(attrs={'placeholder': 'URL изображения'}),
        }

    def image_extension(self, url):
        path = url.split('?')[0].split('#')[0]
        return path.rsplit('.', 1)[-1].lower()

    def clean_url(self):
        """Файл скачивается здесь: битая ссылка не доходит до сохранения."""
        url = self.cleaned_data['url']
        valid_extensions = ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp']
        extension = self.image_extension(url)
        if extension not in valid_extensions:
            raise forms.ValidationError(
                'Неверное расширение файла. Разрешены только JPG, JPEG, PNG, GIF, BMP, WEBP.',
            )
        self.downloaded_image = self.download_image(url)
        return url

    def download_image(self, url):
        try:
            response = requests.get(
                url,
                timeout=15,
                headers={'User-Agent': 'mysocialsite/1.0 (local bookmarks)'},
            )
            response.raise_for_status()
        except requests.RequestException:
            logger.info('Изображение по ссылке не скачалось')
            raise forms.ValidationError('Не удалось скачать изображение.') from None
        content_type = response.headers.get('Content-Type', '')
        if not content_type.startswith('image/'):
            logger.info('По ссылке нет изображения')
            raise forms.ValidationError('По ссылке нет изображения.')
        return response.content

    def save(self, force_insert=False, force_update=False, commit=True):
        image = super().save(commit=False)
        image_url = self.cleaned_data['url']
        name = slugify(image.title) or 'image'
        extension = self.image_extension(image_url)
        image_name = f'{name}.{extension}'
        content = getattr(self, 'downloaded_image', None) or self.download_image(image_url)
        image.image.save(image_name, ContentFile(content), save=False)
        if commit:
            image.save()
        return image
