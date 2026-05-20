# Django Ecommerce Teaching Project

This project is a compact but real Django ecommerce app. It is split by business area so each file has a clear job, which is how production teams usually keep ecommerce code understandable as it grows.

## Features Included

- Authentication: register, login, logout, password reset, secure password hashing.
- Product system: categories, SEO-friendly product URLs, search, filters, pagination, image upload, reviews, ratings, recommendations, caching.
- Cart system: session cart for guests, database cart for logged-in users, AJAX add/update operations.
- Orders: checkout, stock reduction inside a database transaction, order status tracking, email confirmation.
- Payments: Razorpay/Stripe-style demo provider flow with success and failure states.
- Coupons: percent discount codes with active dates.
- Security: CSRF, login-required checkout/orders/payments, form validation, environment variables.
- Deployment prep: Gunicorn, Nginx example, Docker files, static/media settings, production security switches.

## Why The Files Exist

- `config/settings.py`: project-wide configuration. Environment variables keep secrets out of source code.
- `config/urls.py`: root URL router. It delegates URLs to each app.
- `accounts/`: registration and Django auth templates.
- `catalog/`: products, categories, search/filter views, reviews, and recommendations.
- `cart/`: cart model plus `services.py`, which hides the difference between guest session carts and logged-in database carts.
- `orders/`: checkout, order records, order items, stock reduction, and order tracking.
- `payments/`: demo payment attempts and success/failure state changes.
- `coupons/`: reusable discount codes.
- `templates/`: shared HTML. Django looks here because `TEMPLATES["DIRS"]` includes it.
- `static/`: CSS and JavaScript used by the templates.
- `media/`: uploaded product images during local development.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

This project uses a custom user model, so start from a fresh development database before the first real migration. If you previously migrated the scaffold with Django's default `auth.User`, move or remove the old `db.sqlite3`, then run `python manage.py migrate` again.

## Add Sample Data

Use the admin at `http://127.0.0.1:8000/admin/`:

1. Create a category.
2. Create products with price, stock, description, and optional image.
3. Create a coupon with `active=True`, a discount percent, and valid dates.

## Main User Flow

1. Guest opens the product list, searches/filters, and adds products to cart.
2. Cart is stored in the session until the user logs in.
3. Logged-in user checks out. Checkout validates the form and stock.
4. Order items are created and stock is reduced in one transaction.
5. Console email backend prints the order confirmation to the terminal.
6. Demo payment screen lets you simulate success or failure.
7. Successful payment marks the order as paid.

## Commands You Will Use Often

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py check
python manage.py collectstatic
python manage.py runserver
```

## Production Notes

For production, set these environment variables:

```text
DJANGO_SECRET_KEY=long-random-secret
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DJANGO_SECURE_SSL_REDIRECT=True
DEFAULT_FROM_EMAIL=orders@yourdomain.com
```

For PostgreSQL, set:

```text
POSTGRES_DB=ecommerce
POSTGRES_USER=ecommerce_user
POSTGRES_PASSWORD=strong-password
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
```

Run with Gunicorn:

```bash
gunicorn config.wsgi:application --bind 127.0.0.1:8000
```

Nginx should serve `/static/` from `staticfiles/`, `/media/` from `media/`, and proxy the app to Gunicorn. See `nginx.conf.example`.

Docker is optional:

```bash
docker compose up --build
```

## Best Practices In This Code

- Keep domain behavior near the app it belongs to.
- Put cart logic in `cart/services.py` instead of duplicating it in every view.
- Use `select_for_update()` during checkout so stock changes are safe under concurrency.
- Keep payment provider code isolated so real Razorpay/Stripe SDK calls can replace the demo views later.
- Use slugs for product pages so URLs are readable and SEO-friendly.
- Use Django forms and model constraints for validation instead of trusting raw request data.

## Common Mistakes To Avoid

- Do not store payment secrets in code. Use `.env`.
- Do not reduce stock after payment only if your business needs stock reservation during checkout.
- Do not skip CSRF tokens in forms or AJAX requests.
- Do not let uploaded media be served by Django in production; let Nginx or object storage handle it.
- Do not put all ecommerce logic in one giant app. Checkout, catalog, cart, and payments change for different reasons.

## How Companies Usually Structure This

Small teams often start with apps like this project. Larger companies usually split the same responsibilities into services or modules: catalog, pricing, promotions, cart, checkout, inventory, fulfillment, payments, notifications, and customer accounts. The important idea is ownership: each area has a clear boundary, data model, and API so changes in coupons do not accidentally break checkout or product search.
