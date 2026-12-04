from django.apps import AppConfig


class ImagesConfig(AppConfig):
    name = 'images'

    def ready(self):
        # Приёмники регистрируются при импорте модуля.
        import images.signals  # noqa: F401
