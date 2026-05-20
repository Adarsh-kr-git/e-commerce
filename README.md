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

## Template Customization

- Global layout: `templates/base.html`
- Navbar/footer/messages/product card: `templates/includes/`
- Page templates: `templates/pages/`
- Product templates: `templates/products/`
- Cart/order/payment/account templates: their matching folders
- Global CSS variables: `static/css/theme.css`
- Ecommerce page styles: `static/css/pages/store.css`
- Frontend behavior: `static/js/store.js`
