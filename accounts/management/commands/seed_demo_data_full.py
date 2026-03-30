from __future__ import annotations

import random
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import User, UserType
from catalog.models import Category, Parameter, Product, ProductInfo, ProductParameter
from orders.models import Contact, Order, OrderItem
from partners.models import Shop


SEED = 20260324

SHOP_SPECS = [
    {
        'email': 'shop1@example.com',
        'password': 'Shop12345',
        'first_name': 'Алексей',
        'last_name': 'Соколов',
        'company': 'TechPoint',
        'shop_name': 'TechPoint',
    },
    {
        'email': 'shop2@example.com',
        'password': 'Shop12345',
        'first_name': 'Ирина',
        'last_name': 'Волкова',
        'company': 'SmartLine',
        'shop_name': 'SmartLine',
    },
    {
        'email': 'shop3@example.com',
        'password': 'Shop12345',
        'first_name': 'Дмитрий',
        'last_name': 'Морозов',
        'company': 'Digital Space',
        'shop_name': 'Digital Space',
    },
    {
        'email': 'shop4@example.com',
        'password': 'Shop12345',
        'first_name': 'Марина',
        'last_name': 'Лебедева',
        'company': 'NetMarket',
        'shop_name': 'NetMarket',
    },
    {
        'email': 'shop5@example.com',
        'password': 'Shop12345',
        'first_name': 'Павел',
        'last_name': 'Кузнецов',
        'company': 'DeviceHub',
        'shop_name': 'DeviceHub',
    },
]

FIRST_NAMES = [
    'Иван', 'Мария', 'Пётр', 'Елена', 'Сергей', 'Анна', 'Олег', 'Наталья', 'Андрей', 'Татьяна',
    'Виктор', 'Ольга', 'Максим', 'Юлия', 'Никита', 'Светлана', 'Роман', 'Дарья', 'Кирилл', 'Алина',
]
LAST_NAMES = [
    'Иванов', 'Петрова', 'Смирнов', 'Кузнецова', 'Попов', 'Соколова', 'Лебедев', 'Козлова', 'Новиков', 'Морозова',
    'Волков', 'Соловьёва', 'Орлов', 'Тихонова', 'Фёдоров', 'Николаева', 'Егоров', 'Павлова', 'Алексеев', 'Беляева',
]
CITIES = [
    ('Москва', 'Тверская'),
    ('Санкт-Петербург', 'Невский проспект'),
    ('Казань', 'Баумана'),
    ('Екатеринбург', 'Малышева'),
    ('Новосибирск', 'Красный проспект'),
]
POSITIONS = ['Инженер', 'Менеджер', 'Аналитик', 'Разработчик', 'Системный администратор']
COMPANIES = ['ООО Альфа', 'ООО Бета', 'ООО Гамма', 'ООО Дельта', 'ООО Омега']

PRODUCT_CATALOG = {
    'Смартфоны': [
        ('Apple iPhone 15 128GB', 'Современный смартфон с OLED-дисплеем и хорошей автономностью.'),
        ('Samsung Galaxy S24 256GB', 'Флагманский Android-смартфон с ярким AMOLED-экраном.'),
        ('Xiaomi 14 256GB', 'Производительный смартфон с быстрой зарядкой.'),
        ('Google Pixel 9 128GB', 'Смартфон с чистым Android и сильной камерой.'),
        ('Honor Magic 6 Lite', 'Сбалансированное устройство для повседневных задач.'),
    ],
    'Ноутбуки': [
        ('Lenovo ThinkBook 14 G6', 'Компактный ноутбук для офиса и удалённой работы.'),
        ('ASUS VivoBook 15', 'Универсальный ноутбук для дома и обучения.'),
        ('HP ProBook 450 G10', 'Рабочая станция начального уровня для бизнеса.'),
        ('Acer Aspire 5 15', 'Практичный ноутбук с большим экраном.'),
        ('Dell Inspiron 14', 'Надёжный ноутбук для ежедневного использования.'),
    ],
    'Наушники': [
        ('Sony WH-1000XM5', 'Полноразмерные наушники с активным шумоподавлением.'),
        ('Apple AirPods Pro 2', 'Беспроводные наушники с адаптивным шумоподавлением.'),
        ('JBL Tune 770NC', 'Беспроводные наушники с длительным временем работы.'),
        ('Anker Soundcore Liberty 4', 'TWS-наушники с хорошим качеством звука.'),
        ('Huawei FreeBuds 6i', 'Компактные наушники для города и офиса.'),
    ],
    'Мониторы': [
        ('LG UltraFine 27', '27-дюймовый IPS-монитор для работы и мультимедиа.'),
        ('Samsung Odyssey G5 32', 'Игровой монитор с высокой частотой обновления.'),
        ('Dell P2422H', 'Офисный монитор с эргономичной подставкой.'),
        ('AOC 24G2SP', 'Популярный монитор для игр и повседневного использования.'),
        ('Philips 272E1GAJ', 'Доступный монитор с хорошей цветопередачей.'),
    ],
    'Роутеры': [
        ('Keenetic Hopper', 'Домашний роутер с поддержкой Wi‑Fi 6.'),
        ('MikroTik hAP ax3', 'Производительный маршрутизатор для дома и малого офиса.'),
        ('TP-Link Archer AX55', 'Популярный роутер с хорошим покрытием.'),
        ('ASUS RT-AX58U', 'Надёжное устройство с гибкими настройками сети.'),
        ('Xiaomi Router AX3000T', 'Доступный роутер для современных устройств.'),
    ],
    'SSD накопители': [
        ('Samsung 990 EVO 1TB', 'Быстрый NVMe-накопитель для системы и приложений.'),
        ('WD Blue SN580 1TB', 'Энергоэффективный SSD для рабочих станций.'),
        ('Kingston NV2 1TB', 'Доступный SSD для повседневных задач.'),
        ('Crucial T500 1TB', 'Производительный накопитель с высоким ресурсом.'),
        ('ADATA Legend 960 1TB', 'Скоростной SSD для ПК и ноутбуков.'),
    ],
}

PARAMETERS = ['Бренд', 'Модель', 'Цвет', 'Память/Объём', 'Гарантия', 'Интерфейс', 'Диагональ/Размер']


class Command(BaseCommand):
    help = 'Создаёт расширенный набор демонстрационных данных: 5 магазинов, 20 клиентов, каталог и заказы.'

    def add_arguments(self, parser):
        parser.add_argument('--shops', type=int, default=5)
        parser.add_argument('--products-min', type=int, default=10)
        parser.add_argument('--products-max', type=int, default=15)
        parser.add_argument('--buyers', type=int, default=20)
        parser.add_argument('--orders', type=int, default=16)
        parser.add_argument('--clear-demo', action='store_true', help='Удаляет ранее созданные demo-данные перед наполнением.')

    @transaction.atomic
    def handle(self, *args, **options):
        randomizer = random.Random(SEED)

        if options['clear_demo']:
            self._clear_demo_data()

        admin_user = self._create_admin()
        shops = self._create_shops(options['shops'])
        product_infos = self._populate_catalog(shops, options['products_min'], options['products_max'], randomizer)
        buyers = self._create_buyers(options['buyers'])
        self._create_orders(buyers, product_infos, options['orders'], randomizer)

        self.stdout.write(self.style.SUCCESS('Расширенные демонстрационные данные подготовлены.'))
        self.stdout.write(f'Администратор: {admin_user.email} / Admin12345')
        self.stdout.write('Магазины: shop1@example.com ... shop5@example.com / Shop12345')
        self.stdout.write('Покупатели: client01@example.com ... client20@example.com / Client12345')
        self.stdout.write(f'Создано магазинов: {len(shops)}')
        self.stdout.write(f'Создано покупателей: {len(buyers)}')
        self.stdout.write(f'Создано товарных предложений: {len(product_infos)}')

    def _clear_demo_data(self):
        User.objects.filter(email__in=['admin@example.com', 'buyer@example.com', 'shop@example.com']).delete()
        User.objects.filter(email__regex=r'^shop[1-9][0-9]*@example\\.com$').delete()
        User.objects.filter(email__regex=r'^client[0-9]{2}@example\\.com$').delete()
        Shop.objects.filter(name__in=[spec['shop_name'] for spec in SHOP_SPECS]).delete()
        # Каталог и заказы удалятся каскадно через shops/users только частично; явная очистка demo-товаров ниже.
        ProductInfo.objects.filter(shop__name__in=[spec['shop_name'] for spec in SHOP_SPECS]).delete()
        Product.objects.filter(name__icontains='[DEMO]').delete()
        Category.objects.filter(name__in=PRODUCT_CATALOG.keys()).delete()
        Parameter.objects.filter(name__in=PARAMETERS).delete()

    def _create_admin(self) -> User:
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
        admin_user.first_name = 'Admin'
        admin_user.last_name = 'User'
        admin_user.type = UserType.BUYER
        admin_user.email_confirmed = True
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.set_password('Admin12345')
        admin_user.save()
        return admin_user

    def _create_shops(self, requested_count: int) -> list[Shop]:
        shops: list[Shop] = []
        for index, spec in enumerate(SHOP_SPECS[:requested_count], start=1):
            user, _ = User.objects.get_or_create(
                email=spec['email'],
                defaults={
                    'first_name': spec['first_name'],
                    'last_name': spec['last_name'],
                    'company': spec['company'],
                    'position': 'Менеджер магазина',
                    'type': UserType.SHOP,
                    'email_confirmed': True,
                },
            )
            user.first_name = spec['first_name']
            user.last_name = spec['last_name']
            user.company = spec['company']
            user.position = 'Менеджер магазина'
            user.type = UserType.SHOP
            user.email_confirmed = True
            user.set_password(spec['password'])
            user.save()

            shop, _ = Shop.objects.get_or_create(
                user=user,
                defaults={
                    'name': spec['shop_name'],
                    'state': True,
                    'url': f'https://example.com/catalogs/{index}.yaml',
                    'filename': f'/app/sample_data/shop{index}.yaml',
                },
            )
            shop.name = spec['shop_name']
            shop.state = True
            shop.url = f'https://example.com/catalogs/{index}.yaml'
            shop.filename = f'/app/sample_data/shop{index}.yaml'
            shop.save()
            shops.append(shop)
        return shops

    def _populate_catalog(self, shops: list[Shop], products_min: int, products_max: int, randomizer: random.Random) -> list[ProductInfo]:
        for parameter_name in PARAMETERS:
            Parameter.objects.get_or_create(name=parameter_name)

        parameter_map = {parameter.name: parameter for parameter in Parameter.objects.filter(name__in=PARAMETERS)}
        offers: list[ProductInfo] = []

        for shop_index, shop in enumerate(shops, start=1):
            target_count = randomizer.randint(products_min, products_max)
            external_id = shop_index * 100000
            created_for_shop = 0

            catalog_pool = []
            for category_name, items in PRODUCT_CATALOG.items():
                catalog_pool.extend((category_name, item_name, description) for item_name, description in items)
            randomizer.shuffle(catalog_pool)

            for item_index, (category_name, item_name, description) in enumerate(catalog_pool, start=1):
                if created_for_shop >= target_count:
                    break

                category, _ = Category.objects.get_or_create(name=category_name)
                category.shops.add(shop)

                product, _ = Product.objects.get_or_create(
                    name=item_name,
                    category=category,
                    defaults={'description': description},
                )
                if not product.description:
                    product.description = description
                    product.save(update_fields=['description'])

                brand = item_name.split()[0]
                model = f'{brand}-{shop_index:02d}-{item_index:02d}'
                price = self._build_price(category_name, item_index, randomizer)
                rrc = price + Decimal(randomizer.randint(1500, 8000))
                quantity = randomizer.randint(3, 40)

                product_info, _ = ProductInfo.objects.update_or_create(
                    shop=shop,
                    external_id=external_id + item_index,
                    defaults={
                        'product': product,
                        'model': model,
                        'quantity': quantity,
                        'price': price,
                        'price_rrc': rrc,
                    },
                )

                params = {
                    'Бренд': brand,
                    'Модель': model,
                    'Цвет': randomizer.choice(['Black', 'White', 'Silver', 'Blue', 'Graphite']),
                    'Память/Объём': self._storage_for_category(category_name, randomizer),
                    'Гарантия': '12 месяцев',
                    'Интерфейс': self._interface_for_category(category_name),
                    'Диагональ/Размер': self._size_for_category(category_name, randomizer),
                }
                for parameter_name, value in params.items():
                    ProductParameter.objects.update_or_create(
                        product_info=product_info,
                        parameter=parameter_map[parameter_name],
                        defaults={'value': value},
                    )
                offers.append(product_info)
                created_for_shop += 1
        return offers

    def _create_buyers(self, requested_count: int) -> list[User]:
        buyers: list[User] = []
        for index in range(requested_count):
            first_name = FIRST_NAMES[index % len(FIRST_NAMES)]
            last_name = LAST_NAMES[index % len(LAST_NAMES)]
            city, street = CITIES[index % len(CITIES)]
            email = f'client{index + 1:02d}@example.com'
            user, _ = User.objects.get_or_create(
                email=email,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                    'company': COMPANIES[index % len(COMPANIES)],
                    'position': POSITIONS[index % len(POSITIONS)],
                    'type': UserType.BUYER,
                    'email_confirmed': True,
                },
            )
            user.first_name = first_name
            user.last_name = last_name
            user.company = COMPANIES[index % len(COMPANIES)]
            user.position = POSITIONS[index % len(POSITIONS)]
            user.type = UserType.BUYER
            user.email_confirmed = True
            user.set_password('Client12345')
            user.save()

            Contact.objects.update_or_create(
                user=user,
                type=Contact.Type.PHONE,
                defaults={'value': {'phone': f'+7999{index + 1:07d}'}},
            )
            Contact.objects.update_or_create(
                user=user,
                type=Contact.Type.ADDRESS,
                defaults={
                    'value': {
                        'last_name': last_name,
                        'first_name': first_name,
                        'middle_name': 'Александрович' if index % 2 == 0 else 'Игоревна',
                        'email': email,
                        'phone': f'+7999{index + 1:07d}',
                        'address': f'Подъезд {index % 4 + 1}, этаж {index % 12 + 1}, домофон {100 + index}',
                        'city': city,
                        'street': street,
                        'house': str(index % 50 + 1),
                        'building': str(index % 3 + 1),
                        'structure': str(index % 2 + 1),
                        'apartment': str(10 + index),
                    }
                },
            )
            buyers.append(user)
        return buyers

    def _create_orders(self, buyers: list[User], product_infos: list[ProductInfo], requested_orders: int, randomizer: random.Random):
        states = [
            Order.State.NEW,
            Order.State.CONFIRMED,
            Order.State.ASSEMBLED,
            Order.State.SENT,
            Order.State.DELIVERED,
            Order.State.CANCELED,
        ]
        for order_index in range(min(requested_orders, len(buyers))):
            buyer = buyers[order_index]
            contact = buyer.contacts.filter(type=Contact.Type.ADDRESS).first()
            order, _ = Order.objects.get_or_create(
                user=buyer,
                state=states[order_index % len(states)],
                contact=contact,
            )
            if order.items.exists():
                continue
            for product_info in randomizer.sample(product_infos, k=randomizer.randint(2, 4)):
                OrderItem.objects.create(
                    order=order,
                    product_info=product_info,
                    quantity=randomizer.randint(1, 3),
                )

    @staticmethod
    def _build_price(category_name: str, item_index: int, randomizer: random.Random) -> Decimal:
        base_prices = {
            'Смартфоны': 54990,
            'Ноутбуки': 68990,
            'Наушники': 8990,
            'Мониторы': 15990,
            'Роутеры': 6990,
            'SSD накопители': 7490,
        }
        price = base_prices[category_name] + item_index * randomizer.randint(500, 2200)
        return Decimal(price)

    @staticmethod
    def _storage_for_category(category_name: str, randomizer: random.Random) -> str:
        if category_name == 'Смартфоны':
            return randomizer.choice(['128 GB', '256 GB', '512 GB'])
        if category_name == 'Ноутбуки':
            return randomizer.choice(['16/512 GB', '16/1024 GB', '32/1024 GB'])
        if category_name == 'SSD накопители':
            return randomizer.choice(['1 TB', '2 TB'])
        return randomizer.choice(['Стандартный', 'Расширенный'])

    @staticmethod
    def _interface_for_category(category_name: str) -> str:
        mapping = {
            'Смартфоны': 'USB-C',
            'Ноутбуки': 'USB-C / HDMI',
            'Наушники': 'Bluetooth 5.3',
            'Мониторы': 'HDMI / DisplayPort',
            'Роутеры': 'Wi‑Fi 6 / Ethernet',
            'SSD накопители': 'PCIe 4.0 x4',
        }
        return mapping[category_name]

    @staticmethod
    def _size_for_category(category_name: str, randomizer: random.Random) -> str:
        if category_name == 'Смартфоны':
            return randomizer.choice(['6.1"', '6.5"', '6.7"'])
        if category_name == 'Ноутбуки':
            return randomizer.choice(['14"', '15.6"', '16"'])
        if category_name == 'Наушники':
            return randomizer.choice(['Полноразмерные', 'Внутриканальные'])
        if category_name == 'Мониторы':
            return randomizer.choice(['24"', '27"', '32"'])
        if category_name == 'Роутеры':
            return 'Dual Band'
        if category_name == 'SSD накопители':
            return 'M.2 2280'
        return 'Стандартный'
