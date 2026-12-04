from .models import Profile


def create_profile(user, *args, **kwargs):
    """Шаг входа через Google и Яндекс: у пользователя появляется профиль."""
    if user is not None:
        Profile.objects.get_or_create(user=user)
