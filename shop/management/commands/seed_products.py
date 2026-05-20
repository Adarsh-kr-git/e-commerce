from django.core.management.base import BaseCommand

from shop.models import Product


PRODUCTS = [
    {
        'name': 'Aurora Wireless Headphones',
        'slug': 'aurora-wireless-headphones',
        'category': 'electronics',
        'description': 'Noise-isolating wireless headphones with balanced sound, soft ear cups, and a 32-hour battery.',
        'price': '129.00',
        'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=900&q=80',
        'stock': 18,
        'featured': True,
    },
    {
        'name': 'Pulse Smart Watch',
        'slug': 'pulse-smart-watch',
        'category': 'electronics',
        'description': 'A daily smartwatch for notifications, activity tracking, sleep insights, and quick controls.',
        'price': '189.00',
        'image_url': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=900&q=80',
        'stock': 14,
        'featured': True,
    },
    {
        'name': 'Everyday Canvas Tote',
        'slug': 'everyday-canvas-tote',
        'category': 'fashion',
        'description': 'Durable cotton canvas tote with reinforced handles and roomy pockets for daily carry.',
        'price': '42.00',
        'image_url': 'https://images.unsplash.com/photo-1590874103328-eac38a683ce7?auto=format&fit=crop&w=900&q=80',
        'stock': 32,
        'featured': False,
    },
    {
        'name': 'Linen Overshirt',
        'slug': 'linen-overshirt',
        'category': 'fashion',
        'description': 'Breathable linen-blend overshirt with a relaxed fit and clean button-front styling.',
        'price': '76.00',
        'image_url': 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=900&q=80',
        'stock': 24,
        'featured': True,
    },
    {
        'name': 'Ceramic Pour-Over Set',
        'slug': 'ceramic-pour-over-set',
        'category': 'home',
        'description': 'Minimal ceramic dripper and server set designed for slow mornings and consistent coffee.',
        'price': '58.00',
        'image_url': 'https://images.unsplash.com/photo-1442512595331-e89e73853f31?auto=format&fit=crop&w=900&q=80',
        'stock': 21,
        'featured': True,
    },
    {
        'name': 'Cotton Throw Blanket',
        'slug': 'cotton-throw-blanket',
        'category': 'home',
        'description': 'Soft woven throw blanket with a warm texture for sofas, chairs, and bedroom layering.',
        'price': '64.00',
        'image_url': 'https://images.unsplash.com/photo-1583847268964-b28dc8f51f92?auto=format&fit=crop&w=900&q=80',
        'stock': 19,
        'featured': False,
    },
    {
        'name': 'Botanical Skincare Kit',
        'slug': 'botanical-skincare-kit',
        'category': 'beauty',
        'description': 'Three-step skincare set with cleanser, hydrating serum, and daily moisturizer.',
        'price': '84.00',
        'image_url': 'https://images.unsplash.com/photo-1556228720-195a672e8a03?auto=format&fit=crop&w=900&q=80',
        'stock': 27,
        'featured': False,
    },
    {
        'name': 'Amber Candle Trio',
        'slug': 'amber-candle-trio',
        'category': 'beauty',
        'description': 'A set of clean-burning scented candles with amber, cedar, and citrus notes.',
        'price': '39.00',
        'image_url': 'https://images.unsplash.com/photo-1603006905003-be475563bc59?auto=format&fit=crop&w=900&q=80',
        'stock': 40,
        'featured': False,
    },
]


class Command(BaseCommand):
    help = 'Create starter products for the ecommerce demo.'

    def handle(self, *args, **options):
        created = 0
        for data in PRODUCTS:
            _, was_created = Product.objects.update_or_create(
                slug=data['slug'],
                defaults=data,
            )
            created += int(was_created)

        self.stdout.write(self.style.SUCCESS(f'Seeded {len(PRODUCTS)} products ({created} new).'))
