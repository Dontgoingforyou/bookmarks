document.querySelectorAll('a.bookmarklet').forEach(function(link) {
    link.addEventListener('click', function(event) {
        event.preventDefault();
        if (window.bookmarkletLaunch) {
            window.bookmarkletLaunch();
            return;
        }
        var script = document.createElement('script');
        script.src = window.location.origin + '/static/js/bookmarklet.js?r=' +
            Math.floor(Math.random() * 9999999999999999);
        document.body.appendChild(script);
    });
});
