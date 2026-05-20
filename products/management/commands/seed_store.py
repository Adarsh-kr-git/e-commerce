from django.core.management.base import BaseCommand

from cart.models import Coupon
from products.models import Brand, Category, Product, ProductImage, ProductVariant


CATALOG = [
    ('electronics', 'Electronics'),
    ('fashion', 'Fashion'),
    ('home', 'Home'),
    ('beauty', 'Beauty'),
]

BRANDS = ['UrbanCart', 'Northline', 'Aster', 'Velora']

PRODUCTS = [
    ('Aurora Wireless Headphones', 'electronics', 'Aster', '129.00', 'Noise-isolating headphones with balanced sound and a 32-hour battery.', 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=900&q=80', True, True),
    ('Pulse Smart Watch', 'electronics', 'Northline', '189.00', 'Smartwatch for activity tracking, notifications, and sleep insights.', 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=900&q=80', True, False),
    ('Everyday Canvas Tote', 'fashion', 'UrbanCart', '42.00', 'Durable cotton canvas tote with reinforced handles and roomy pockets.', 'https://images.unsplash.com/photo-1590874103328-eac38a683ce7?auto=format&fit=crop&w=900&q=80', False, False),
    ('Linen Overshirt', 'fashion', 'Velora', '76.00', 'Breathable linen-blend overshirt with a relaxed fit.', 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=900&q=80', True, True),
    ('Ceramic Pour-Over Set', 'home', 'UrbanCart', '58.00', 'Minimal ceramic dripper and server set for consistent coffee.', 'https://images.unsplash.com/photo-1442512595331-e89e73853f31?auto=format&fit=crop&w=900&q=80', True, False),
    ('Cotton Throw Blanket', 'home', 'Northline', '64.00', 'Soft woven throw blanket for sofas and bedroom layering.', 'https://images.unsplash.com/photo-1583847268964-b28dc8f51f92?auto=format&fit=crop&w=900&q=80', False, False),
    ('Botanical Skincare Kit', 'beauty', 'Velora', '84.00', 'Three-step skincare set with cleanser, serum, and moisturizer.', 'https://images.unsplash.com/photo-1556228720-195a672e8a03?auto=format&fit=crop&w=900&q=80', True, False),
    ('Amber Candle Trio', 'beauty', 'Aster', '39.00', 'Clean-burning scented candles with amber, cedar, and citrus notes.', 'https://images.unsplash.com/photo-1603006905003-be475563bc59?auto=format&fit=crop&w=900&q=80', False, True),
]


class Command(BaseCommand):
    help = 'Seed categories, brands, products, variants, gallery images, and coupon data.'

    def handle(self, *args, **options):
        categories = {
            slug: Category.objects.update_or_create(slug=slug, defaults={'name': name})[0]
            for slug, name in CATALOG
        }
        brands = {
            name: Brand.objects.update_or_create(slug=name.lower(), defaults={'name': name})[0]
            for name in BRANDS
        }
        for index, (name, category_slug, brand_name, price, description, image_url, featured, flash_sale) in enumerate(PRODUCTS, start=1):
            slug = name.lower().replace(' ', '-')
            product, _ = Product.objects.update_or_create(
                slug=slug,
                defaults={
                    'category': categories[category_slug],
                    'brand': brands[brand_name],
                    'name': name,
                    'sku': f'UC-{index:04d}',
                    'description': description,
                    'price': price,
                    'compare_at_price': None,
                    'rating': '4.60',
                    'stock': 25 + index,
                    'image_url': image_url,
                    'featured': featured,
                    'flash_sale': flash_sale,
                    'is_active': True,
                },
            )
            ProductImage.objects.get_or_create(product=product, image_url=image_url, defaults={'alt_text': name})
            ProductVariant.objects.get_or_create(product=product, size='Standard', color='Default', defaults={'stock': product.stock})

        Coupon.objects.update_or_create(code='WELCOME10', defaults={'discount_percent': 10, 'active': True})
        self.stdout.write(self.style.SUCCESS('Seeded ecommerce catalog and WELCOME10 coupon.'))
