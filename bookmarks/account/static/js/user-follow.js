const followerSuffix = (count) => {
    const number = Math.abs(count);
    const mod10 = number % 10;
    const mod100 = number % 100;

    if (mod10 === 1 && mod100 !== 11) {
        return '';
    }
    if (mod10 >= 2 && mod10 <= 4 && !(mod100 >= 12 && mod100 <= 14)) {
        return 'а';
    }
    return 'ов';
};

const csrfToken = () => {
    const match = document.cookie.match(/(?:^|; )csrftoken=([^;]*)/);
    return match ? decodeURIComponent(match[1]) : '';
};

const followLabel = (action) => (action === 'follow' ? 'Подписаться' : 'Отписаться');

const button = document.querySelector('button.follow-button');

if (button) {
    button.addEventListener('click', () => {
        const formData = new FormData();
        formData.append('id', button.dataset.id);
        formData.append('action', button.dataset.action);
        button.disabled = true;

        fetch(button.dataset.url, {
            method: 'POST',
            headers: {'X-CSRFToken': csrfToken()},
            body: formData,
            mode: 'same-origin',
        })
            .then((response) => {
                if (response.redirected) {
                    window.location.assign(response.url);
                    return null;
                }
                if (!response.ok) {
                    return null;
                }
                return response.json();
            })
            .then((data) => {
                if (!data || data.status !== 'ok') {
                    return;
                }
                const previousAction = button.dataset.action;
                const action = previousAction === 'follow' ? 'unfollow' : 'follow';
                button.dataset.action = action;
                button.textContent = followLabel(action);

                const stat = document.querySelector('[data-stat="followers"]');
                const countNode = stat.querySelector('.profile-stat-count');
                const label = stat.querySelector('.profile-stat-label');
                const total = previousAction === 'follow'
                    ? parseInt(countNode.textContent, 10) + 1
                    : parseInt(countNode.textContent, 10) - 1;
                countNode.textContent = String(total);
                label.textContent = `подписчик${followerSuffix(total)}`;
            })
            .finally(() => {
                button.disabled = false;
            });
    });
}
