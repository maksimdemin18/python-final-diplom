
from celery import shared_task

from .models import Shop
from .services import (
    export_catalog_to_payload,
    import_catalog_from_payload,
    load_catalog_text_for_shop,
    parse_yaml_text,
    render_catalog_yaml,
)


@shared_task(name='do_import')
def do_import(shop_id: int, yaml_text: str | None = None, url: str = '', filename: str = '') -> dict:
    shop = Shop.objects.get(id=shop_id)
    if yaml_text:
        source_text = yaml_text
    else:
        source_text = load_catalog_text_for_shop(shop, url=url, filename=filename)
    payload = parse_yaml_text(source_text)
    result = import_catalog_from_payload(shop, payload)
    result['shop_id'] = shop.id
    return result


@shared_task(name='do_export')
def do_export(shop_id: int) -> dict:
    shop = Shop.objects.get(id=shop_id)
    payload = export_catalog_to_payload(shop)
    yaml_text = render_catalog_yaml(payload)
    return {
        'filename': f'shop_{shop.id}_catalog.yaml',
        'yaml': yaml_text,
    }
