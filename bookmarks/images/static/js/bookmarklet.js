var siteUrl = 'https://localhost:8000';
var minWidth = 250;
var minHeight = 250;

function paint(element, styles) {
    Object.keys(styles).forEach(function(name) {
        element.style[name] = styles[name];
    });
}

function bookmarkletLaunch() {
    var bookmarklet = document.getElementById('bookmarklet');

    if (!bookmarklet) {
        bookmarklet = document.createElement('div');
        bookmarklet.id = 'bookmarklet';
        paint(bookmarklet, {
            position: 'fixed',
            top: '1rem',
            right: '1rem',
            zIndex: '2147483646',
            boxSizing: 'border-box',
            width: 'min(22rem, calc(100vw - 2rem))',
            maxHeight: 'calc(100vh - 2rem)',
            padding: '1rem 1rem 0.9rem',
            overflow: 'auto',
            border: '1px solid #d5e0ee',
            borderRadius: '1.25rem',
            background: '#fff',
            boxShadow: '0 18px 50px rgba(23, 32, 51, 0.18)',
            color: '#172033',
            fontFamily: 'system-ui, sans-serif',
            fontSize: '16px',
            lineHeight: '1.4',
            textAlign: 'left'
        });

        var close = document.createElement('a');
        close.href = '#';
        close.textContent = '\u00d7';
        paint(close, {
            position: 'absolute',
            top: '0.65rem',
            right: '0.8rem',
            color: '#5c6b82',
            fontSize: '1.5rem',
            fontWeight: '700',
            lineHeight: '1',
            textDecoration: 'none',
            cursor: 'pointer'
        });
        close.addEventListener('click', function(event) {
            event.preventDefault();
            bookmarklet.style.display = 'none';
        });

        var heading = document.createElement('h2');
        heading.textContent = 'Добавить изображение';
        paint(heading, {
            margin: '0 1.5rem 0.85rem 0',
            color: '#172033',
            fontSize: '1.15rem',
            fontWeight: '700',
            letterSpacing: '-0.03em',
            lineHeight: '1.2',
            fontFamily: 'inherit'
        });

        var images = document.createElement('div');
        images.className = 'images';
        paint(images, {
            display: 'grid',
            gridTemplateColumns: 'repeat(2, minmax(0, 1fr))',
            gap: '0.55rem'
        });

        bookmarklet.appendChild(close);
        bookmarklet.appendChild(heading);
        bookmarklet.appendChild(images);
        document.body.appendChild(bookmarklet);
    }

    var imagesContainer = bookmarklet.querySelector('.images');
    imagesContainer.innerHTML = '';
    bookmarklet.style.display = 'block';

    document.querySelectorAll('img').forEach(function(image) {
        var path = image.src.split('?')[0].split('#')[0].toLowerCase();
        var allowed = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'].some(function(extension) {
            return path.endsWith(extension);
        });
        if (!allowed || bookmarklet.contains(image)) {
            return;
        }
        if (image.naturalWidth < minWidth || image.naturalHeight < minHeight) {
            return;
        }
        var thumb = document.createElement('img');
        thumb.src = image.src;
        thumb.alt = 'Сохранить изображение';
        paint(thumb, {
            display: 'block',
            width: '100%',
            height: '6.5rem',
            objectFit: 'cover',
            border: '1px solid #d5e0ee',
            borderRadius: '0.75rem',
            background: '#f7faff',
            cursor: 'pointer',
            boxSizing: 'border-box'
        });
        thumb.addEventListener('click', function() {
            var title = document.title || '';
            if (title.length > 200) {
                title = title.slice(0, 200);
            }
            var shareUrl = siteUrl + '/images/create/?url=' +
                encodeURIComponent(image.src) +
                '&title=' + encodeURIComponent(title);
            window.open(shareUrl, '_blank');
        });
        imagesContainer.appendChild(thumb);
    });

    if (!imagesContainer.children.length) {
        var note = document.createElement('p');
        note.textContent = 'На этой странице нет картинок крупнее 250 пикселей.';
        paint(note, {
            gridColumn: '1 / -1',
            margin: '0',
            color: '#5c6b82',
            fontSize: '0.92rem'
        });
        imagesContainer.appendChild(note);
    }
}

bookmarkletLaunch();
