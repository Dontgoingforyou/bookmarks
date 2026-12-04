from django.db import migrations


def fill_total_likes(apps, schema_editor):
    Image = apps.get_model('images', 'Image')
    for image in Image.objects.iterator():
        total = image.users_like.count()
        if image.total_likes != total:
            Image.objects.filter(pk=image.pk).update(total_likes=total)


class Migration(migrations.Migration):

    dependencies = [
        ('images', '0002_image_total_likes_and_more'),
    ]

    operations = [
        migrations.RunPython(fill_total_likes, migrations.RunPython.noop),
    ]
