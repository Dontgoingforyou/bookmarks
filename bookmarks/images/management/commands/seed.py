import io

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image as PilImage

from account.models import Contact, Profile
from actions.utils import create_action
from images import utils
from images.models import Image

DEMO_PASSWORD = 'demo-pass-1'
PEOPLE = (
    ('demo-anna', 'Анна', 'Соколова', (20, 120, 110)),
    ('demo-boris', 'Борис', 'Лебедев', (180, 96, 64)),
    ('demo-vera', 'Вера', 'Орлова', (90, 110, 170)),
)
PICTURES = (
    ('demo-anna', 'Горы', 'Хребет на рассвете', (70, 110, 140), 12),
    ('demo-anna', 'Море', 'Тихая бухта', (40, 130, 150), 9),
    ('demo-boris', 'Ночной город', 'Огни на набережной', (48, 56, 96), 7),
    ('demo-boris', 'Поле', 'Дорога через пшеницу', (150, 130, 60), 4),
    ('demo-vera', 'Мост', 'Река под арками', (90, 90, 100), 3),
    ('demo-vera', 'Лес', 'Тропа после дождя', (40, 90, 60), 1),
)
FOLLOWS = (
    ('demo-anna', 'demo-boris'),
    ('demo-anna', 'demo-vera'),
    ('demo-boris', 'demo-vera'),
)
LIKES = (
    ('demo-boris', 'Горы'),
    ('demo-vera', 'Горы'),
    ('demo-anna', 'Ночной город'),
    ('demo-boris', 'Лес'),
)


class Command(BaseCommand):
    help = 'Тестовые люди, изображения и лента.'

    def handle(self, *args, **options):
        users = {
            username: self._person(username, first, last, color)
            for username, first, last, color in PEOPLE
        }
        images = {}
        for username, title, description, color, views in PICTURES:
            images[title] = self._picture(users[username], title, description, color, views)
        for source, target in FOLLOWS:
            self._follow(users[source], users[target])
        for username, title in LIKES:
            self._like(users[username], images[title])
        self.stdout.write('Готово. Вход: demo-anna, пароль demo-pass-1')

    def _person(self, username, first, last, color):
        user, created = get_user_model().objects.get_or_create(
            username=username,
            defaults={'first_name': first, 'last_name': last, 'email': f'{username}@example.com'},
        )
        if created:
            user.set_password(DEMO_PASSWORD)
            user.save(update_fields=['password'])
        profile, _ = Profile.objects.get_or_create(user=user)
        if not profile.photo:
            profile.photo.save(f'{username}.png', ContentFile(self._png(color, (256, 256))), save=True)
        return user

    def _picture(self, user, title, description, color, views):
        image = Image.objects.filter(user=user, title=title).first()
        if image is None:
            image = Image(user=user, title=title, url='https://example.com/demo.png', description=description)
            filename = f'{user.username}-{views}.png'
            image.image.save(filename, ContentFile(self._png(color, (960, 640))), save=True)
            create_action(user, 'добавил(а) изображение', image)
        self._remember_views(image, views)
        return image

    def _follow(self, source, target):
        _, created = Contact.objects.get_or_create(user_from=source, user_to=target)
        if created:
            create_action(source, 'подписался(лась) на', target)

    def _like(self, user, image):
        if image.users_like.filter(pk=user.pk).exists():
            return
        image.users_like.add(user)
        create_action(user, 'поставил(а) лайк', image)

    def _remember_views(self, image, score):
        """Уже записанный счётчик повторный запуск не затирает."""
        if utils.r.zscore('image_ranking', image.id) is not None:
            return
        utils.r.set(f'image:{image.id}:views', score)
        utils.r.zincrby('image_ranking', score, image.id)

    def _png(self, color, size):
        buffer = io.BytesIO()
        PilImage.new('RGB', size, color).save(buffer, format='PNG')
        return buffer.getvalue()
