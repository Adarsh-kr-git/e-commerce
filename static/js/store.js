function getCookie(name) {
    return document.cookie.split(';').map((item) => item.trim()).find((item) => item.startsWith(`${name}=`))?.split('=')[1] || '';
}

function toast(message) {
    const node = document.createElement('div');
    node.className = 'toast';
    node.textContent = message;
    document.body.appendChild(node);
    setTimeout(() => node.remove(), 2600);
}

document.querySelector('.nav-toggle')?.addEventListener('click', () => {
    document.querySelector('[data-nav]')?.classList.toggle('open');
});

document.querySelectorAll('.ajax-cart-form').forEach((form) => {
    form.addEventListener('submit', async (event) => {
        event.preventDefault();
        const response = await fetch(form.action, {
            method: 'POST',
            headers: {
                'X-CSRFToken': decodeURIComponent(getCookie('csrftoken')),
                'X-Requested-With': 'XMLHttpRequest',
            },
            body: new FormData(form),
        });
        if (!response.ok) {
            form.submit();
            return;
        }
        const data = await response.json();
        document.querySelector('#cart-count').textContent = data.cart_count;
        toast(data.message || 'Cart updated.');
    });
});

document.querySelectorAll('[data-image]').forEach((button) => {
    button.addEventListener('click', () => {
        const image = document.querySelector('#main-product-image');
        if (image) image.src = button.dataset.image;
    });
});

const suggestInput = document.querySelector('#suggest-search');
const suggestions = document.querySelector('#suggestions');
suggestInput?.addEventListener('input', async () => {
    const q = suggestInput.value.trim();
    if (!q) {
        suggestions.innerHTML = '';
        return;
    }
    const response = await fetch(`/shop/search-suggestions/?q=${encodeURIComponent(q)}`);
    const data = await response.json();
    suggestions.innerHTML = data.results.map((item) => `<a href="/shop/${item.slug}/">${item.name}</a>`).join('');
});
