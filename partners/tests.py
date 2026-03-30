from django.test import TestCase

from accounts.models import User, UserType
from partners.models import Shop
from partners.services import import_catalog_from_payload


class ImportServiceTest(TestCase):
    def test_import_catalog(self):
        user = User.objects.create_user(email='shop@example.com', password='strongpass123', type=UserType.SHOP)
        shop = Shop.objects.create(name='Shop', user=user)
        payload = {
            'shop': 'Shop',
            'categories': [{'id': 1, 'name': 'Телефоны'}],
            'goods': [{
                'id': 100,
                'category': 1,
                'model': 'model-1',
                'name': 'Тестовый телефон',
                'description': 'Описание',
                'price': 1000,
                'price_rrc': 1200,
                'quantity': 5,
                'parameters': {'Цвет': 'Черный'}
            }],
        }
        result = import_catalog_from_payload(shop, payload)
        self.assertEqual(result['imported_count'], 1)
