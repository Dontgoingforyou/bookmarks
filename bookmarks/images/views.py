import logging

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import FETCH_PEERS, Prefetch
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from actions.utils import create_action
from .forms import ImageCreateForm
from .models import Image
from .utils import count_image_view, r

User = get_user_model()
logger = logging.getLogger(__name__)


@login_required
def image_create(request):
    if request.method == 'POST':
        form = ImageCreateForm(data=request.POST)
        if form.is_valid():
            new_image = form.save(commit=False)
            new_image.user = request.user
            new_image.save()
            logger.info('Изображение %s сохранено', new_image.id)
            messages.success(request, 'Изображение добавлено')
            create_action(request.user, 'добавил(а) изображение', new_image)
            return redirect(new_image.get_absolute_url())
        else:
            messages.error(request, 'Ошибка при добавлении изображения')
    else:
        form = ImageCreateForm(data=request.GET or None)
    return render(request, 'images/image/create.html', {'section': 'images', 'form': form})


def image_detail(request, id, slug):
    liked_users = User.objects.select_related('profile')
    image = get_object_or_404(
        Image.objects.prefetch_related(Prefetch('users_like', queryset=liked_users)),
        id=id,
        slug=slug,
    )
    total_views = count_image_view(request, image)
    return render(request, 'images/image/detail.html', {'section': 'images', 'image': image, 'total_views': total_views})


@login_required
@require_POST
def image_like(request):
    image_id = request.POST.get('id')
    action = request.POST.get('action')
    if image_id and action:
        try:
            image = Image.objects.get(id=image_id)
            if action == 'like':
                image.users_like.add(request.user)
                create_action(request.user, 'поставил(а) лайк', image)
            else:
                image.users_like.remove(request.user)
            return JsonResponse({'status': 'ok'})
        except Image.DoesNotExist:
            return JsonResponse({'status': 'error'})
    return JsonResponse({'status': 'error'})


@login_required
def image_list(request):
    """Пустая следующая страница для догрузки отвечает пустым телом."""
    images = Image.objects.fetch_mode(FETCH_PEERS)
    paginator = Paginator(images, 8)
    page = request.GET.get('page')
    images_only = request.GET.get('images_only')
    try:
        images = paginator.page(page)
    except PageNotAnInteger:
        images = paginator.page(1)
    except EmptyPage:
        if images_only:
            return HttpResponse('')
        images = paginator.page(paginator.num_pages)
    if images_only:
        return render(request, 'images/image/list.html#cards', {'section': 'images', 'images': images})
    return render(request, 'images/image/list.html', {'section': 'images', 'images': images})


@login_required
def image_ranking(request):
    """Порядок берётся из Redis: выборка из базы его не сохраняет."""
    image_ranking = r.zrange('image_ranking', 0, 9, desc=True)
    image_ranking_ids = [int(id) for id in image_ranking]
    most_viewed = list(Image.objects.filter(id__in=image_ranking_ids).fetch_mode(FETCH_PEERS))
    most_viewed.sort(key=lambda x: image_ranking_ids.index(x.id))
    return render(request, 'images/image/ranking.html', {'section': 'images', 'most_viewed': most_viewed})
