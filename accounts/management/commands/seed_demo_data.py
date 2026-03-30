
from pathlib import Path

from django.core.management.base import BaseCommand

from accounts.models import User, UserType
from orders.models import Contact
from partners.models import Shop
from partners.services import import_catalog_from_payload, parse_yaml_text


class Command(BaseCommand):
    help = 'Создаёт демонстрационные аккаунты и загружает тестовый каталог магазина.'

    def handle(self, *args, **options):
        admin_user, _ = User.objects.get_or_create(
            email='admin@example.com',
            defaults={
                'first_name': 'Admin',
                'last_name': 'User',
                'type': UserType.BUYER,
                'email_confirmed': True,
                'is_staff': True,
                'is_superuser': True,
            },
        )
        admin_user.type = UserType.BUYER
        admin_user.email_confirmed = True
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.set_password('Admin12345')
        admin_user.save()

        shop_user, _ = User.objects.get_or_create(
            email='shop@example.com',
            defaults={
                'first_name': 'Shop',
                'last_name': 'User',
                'company': 'Учебный магазин',
                'type': UserType.SHOP,
                'email_confirmed': True,
            },
        )
        shop_user.type = UserType.SHOP
        shop_user.company = 'Учебный магазин'
        shop_user.email_confirmed = True
        shop_user.set_password('Shop12345')
        shop_user.save()

        buyer_user, _ = User.objects.get_or_create(
            email='buyer@example.com',
            defaults={
                'first_name': 'Buyer',
                'last_name': 'User',
                'company': 'Demo Buyer',
                'type': UserType.BUYER,
                'email_confirmed': True,
            },
        )
        buyer_user.type = UserType.BUYER
        buyer_user.company = 'Demo Buyer'
        buyer_user.email_confirmed = True
        buyer_user.set_password('Buyer12345')
        buyer_user.save()

        yaml_path = Path(__file__).resolve().parents[3] / 'sample_data' / 'shop1.yaml'
        shop, _ = Shop.objects.get_or_create(
            user=shop_user,
            defaults={
                'name': 'Учебный магазин',
                'state': True,
                'filename': str(yaml_path),
            },
        )
        shop.name = 'Учебный магазин'
        shop.state = True
        shop.filename = str(yaml_path)
        shop.save()

        payload = parse_yaml_text(yaml_path.read_text(encoding='utf-8'))
        import_catalog_from_payload(shop, payload)

        Contact.objects.update_or_create(
            user=buyer_user,
            type=Contact.Type.PHONE,
            defaults={
                'value': {
                    'phone': '+79990000000',
                }
            },
        )
        Contact.objects.get_or_create(
            user=buyer_user,
            type=Contact.Type.ADDRESS,
            value={
                'last_name': 'Buyer',
                'first_name': 'User',
                'middle_name': '',
                'email': 'buyer@example.com',
                'phone': '+79990000000',
                'address': 'Квартира для теста',
                'city': 'Москва',
                'street': 'Тверская',
                'house': '1',
                'building': '',
                'structure': '',
                'apartment': '10',
            },
        )

        self.stdout.write(self.style.SUCCESS('Демонстрационные данные подготовлены.'))
        self.stdout.write('admin@example.com / Admin12345')
        self.stdout.write('shop@example.com / Shop12345')
        self.stdout.write('buyer@example.com / Buyer12345')
