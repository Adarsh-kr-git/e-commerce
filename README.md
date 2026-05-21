# UrbanCart Django Ecommerce Platform

A modular full-stack ecommerce platform built with Django, HTML, CSS, and JavaScript.

## Features

- Modular apps: `accounts`, `products`, `cart`, `orders`, `payments`, `dashboard`, `core`
- Product catalog with categories, brands, variants, gallery, filters, sorting, search suggestions, and pagination
- Django authentication: register, login/logout, email verification via console email, password reset, profile, addresses
- Session cart with AJAX add-to-cart, quantity updates, removal, subtotal, tax, shipping, and coupon support
- Checkout, order history, tracking, invoice page, and demo payment flow for Stripe/Razorpay/COD placeholders
- Custom admin registrations and staff dashboard analytics
- Reusable templates: `base.html`, `templates/includes/`, app-specific template folders
- Static assets separated by global theme and page styles
- Floating AI support chatbot with OpenAI API backend proxy, localStorage memory, dark mode, markdown/code rendering, file context, voice input, text-to-speech, rate limiting, admin prompt settings, and PWA assets
- `.env` configuration, media/static setup, PostgreSQL-ready settings, Gunicorn/Whitenoise deployment dependencies

## Run Locally

```powershell
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_store
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

Admin is available at `http://127.0.0.1:8000/admin/`.

Staff dashboard is available at `http://127.0.0.1:8000/dashboard/`.

Use coupon `WELCOME10` in the cart.

## AI Chatbot

The chatbot is included globally through `templates/includes/ai_chatbot.html`, styled in `static/css/ai-chatbot.css`, powered by `static/js/ai-chatbot.js`, and served securely through the Django endpoint at `/api/chatbot/message/`.

Set your API key in `.env`:

```powershell
OPENAI_API_KEY=your_api_key_here
OPENAI_CHATBOT_MODEL=gpt-5.2
CHATBOT_SYSTEM_PROMPT=You are UrbanCart Assistant, a helpful ecommerce customer support chatbot.
```

Run migrations so the chatbot prompt can be configured in Django admin:

```powershell
python manage.py migrate
```

In Django admin, add or edit `Chatbot settings` to control the system prompt, model name, memory length, and response length without changing code. API keys are never exposed to frontend JavaScript.

The backend uses OpenAI's Responses API from the server side. The frontend supports markdown formatting, basic syntax highlighting, session memory saved in `localStorage`, text-file uploads as AI context, voice input, text-to-speech, multi-language response preferences, loading states, mobile responsiveness, and clear error messages. Basic per-session/IP rate limiting is implemented in `core/views.py`.

Deployment notes:

- Shared hosting: deploy as a normal Django app with Passenger, cPanel Python app, or a WSGI-compatible host. Add `OPENAI_API_KEY` in the host's environment variable panel.
- VPS: run with Gunicorn and Nginx, keep `.env` outside public web roots, and serve static files with Whitenoise or Nginx.
- Cloud platforms: set `OPENAI_API_KEY`, `OPENAI_CHATBOT_MODEL`, and `CHATBOT_SYSTEM_PROMPT` in the platform secrets/settings UI, then run migrations during release.
- Production security: use HTTPS, keep `DEBUG=False`, set `ALLOWED_HOSTS`, and tune the chatbot rate limit in `core/views.py` for expected traffic.

Official OpenAI references used: the OpenAI quickstart recommends storing API keys in environment variables and using the server-side API, and the text generation guide describes the Responses API as the recommended API for new projects.

## Template Customization

- Global layout: `templates/base.html`
- Navbar/footer/messages/product card: `templates/includes/`
- Page templates: `templates/pages/`
- Product templates: `templates/products/`
- Cart/order/payment/account templates: their matching folders
- Global CSS variables: `static/css/theme.css`
- Ecommerce page styles: `static/css/pages/store.css`
- Frontend behavior: `static/js/store.js`
