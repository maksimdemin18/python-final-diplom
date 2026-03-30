
from collections.abc import Iterable
from pathlib import Path
from urllib.request import urlopen

import yaml
from django.conf import settings
from django.db import transaction

from catalog.models import Category, Parameter, Product, ProductInfo, ProductParameter

from .models import Shop


def parse_yaml_text(yaml_text: str) -> dict:
    payload = yaml.safe_load(yaml_text)
    if not isinstance(payload, dict):
        raise ValueError('YAML должен содержать объект верхнего уровня.')
    return payload


def load_catalog_text_for_shop(shop: Shop, url: str = '', filename: str = '') -> str:
    if url:
        with urlopen(url, timeout=10) as response:
            return response.read().decode('utf-8')

    if filename:
        file_path = Path(filename)
        if not file_path.is_absolute():
            file_path = Path(settings.BASE_DIR) / file_path
        return file_path.read_text(encoding='utf-8')

    if shop.url:
        with urlopen(shop.url, timeout=10) as response:
            return response.read().decode('utf-8')

    if shop.filename:
        file_path = Path(shop.filename)
        if not file_path.is_absolute():
            file_path = Path(settings.BASE_DIR) / file_path
        return file_path.read_text(encoding='utf-8')

    raise ValueError('У магазина не задан url или filename для импорта каталога.')


@transaction.atomic
def import_catalog_from_payload(shop: Shop, payload: dict) -> dict:
    if payload.get('shop'):
        shop.name = payload['shop']
        shop.save(update_fields=['name', 'updated_at'])

    categories_map: dict[int, Category] = {}
    imported_category_ids: list[int] = []
    for category_data in payload.get('categories', []):
        category, _ = Category.objects.get_or_create(name=category_data['name'])
        category.shops.add(shop)
        categories_map[int(category_data['id'])] = category
        imported_category_ids.append(category.id)

    ProductInfo.objects.filter(shop=shop).delete()

    imported_count = 0
    for good in payload.get('goods', []):
        category = categories_map.get(int(good['category']))
        if category is None:
            raise ValueError(f"Категория с id={good['category']} отсутствует в YAML.")

        product, _ = Product.objects.get_or_create(
            name=good['name'],
            category=category,
            defaults={'description': good.get('description', '')},
        )
        description = good.get('description', '')
        if description and product.description != description:
            product.description = description
            product.save(update_fields=['description'])

        product_info = ProductInfo.objects.create(
            product=product,
            shop=shop,
            external_id=good['id'],
            model=good.get('model', ''),
            quantity=good.get('quantity', 0),
            price=good.get('price', 0),
            price_rrc=good.get('price_rrc', 0),
        )

        parameters = good.get('parameters', {})
        if isinstance(parameters, dict):
            items: Iterable[tuple[str, str]] = parameters.items()
        else:
            items = []

        for param_name, param_value in items:
            parameter, _ = Parameter.objects.get_or_create(name=str(param_name))
            ProductParameter.objects.create(
                product_info=product_info,
                parameter=parameter,
                value=str(param_value),
            )

        imported_count += 1

    if imported_category_ids:
        shop.categories.set(imported_category_ids)

    return {'imported_count': imported_count}


def export_catalog_to_payload(shop: Shop) -> dict:
    product_infos = (
        ProductInfo.objects.filter(shop=shop)
        .select_related('product', 'product__category')
        .prefetch_related('parameters__parameter')
        .order_by('external_id')
    )

    categories: list[dict] = []
    category_ids: dict[int, int] = {}
    goods: list[dict] = []

    for product_info in product_infos:
        category = product_info.product.category
        if category.id not in category_ids:
            export_category_id = len(category_ids) + 1
            category_ids[category.id] = export_category_id
            categories.append({'id': export_category_id, 'name': category.name})

        goods.append(
            {
                'id': product_info.external_id,
                'category': category_ids[category.id],
                'name': product_info.product.name,
                'description': product_info.product.description,
                'model': product_info.model,
                'price': float(product_info.price),
                'price_rrc': float(product_info.price_rrc),
                'quantity': product_info.quantity,
                'parameters': {
                    parameter_value.parameter.name: parameter_value.value
                    for parameter_value in product_info.parameters.all()
                },
            }
        )

    return {
        'shop': shop.name,
        'categories': categories,
        'goods': goods,
    }


def render_catalog_yaml(payload: dict) -> str:
    return yaml.safe_dump(payload, allow_unicode=True, sort_keys=False)
