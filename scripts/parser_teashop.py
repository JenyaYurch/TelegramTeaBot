from __future__ import annotations

import json
import re
import time
from typing import Any, Dict, List, Optional
import logging
import argparse

import requests
from bs4 import BeautifulSoup

from core.models_teashop import Tea, SessionLocal


def clean_description(html: str) -> str:
    soup = BeautifulSoup(html, 'html.parser')
    for tag in soup.find_all(['div', 'img'], class_='wp-caption alignnone'):
        tag.decompose()
    text = soup.get_text(separator='\n', strip=True)
    return text


def extract_breadcrumbs(soup: BeautifulSoup) -> tuple[Optional[str], Optional[str]]:
    breadcrumbs = soup.select('ul.breadcrumbs li a')
    category = breadcrumbs[-2].get_text(strip=True) if len(breadcrumbs) >= 2 else None
    subcategory = breadcrumbs[-1].get_text(strip=True) if len(breadcrumbs) >= 1 else None
    return category, subcategory


logger = logging.getLogger(__name__)
logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)


def parse_catalog(session: Optional[requests.Session] = None, max_pages: int = 1) -> List[Dict[str, Any]]:
    base_url = "https://www.teashop.by/shop/"
    teas: List[Dict[str, Any]] = []
    page = 1
    sess = session or requests.Session()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0 Safari/537.36",
        "Accept-Language": "ru,en;q=0.9",
    }
    while True:
        url = base_url if page == 1 else f"{base_url}page/{page}/"
        logger.info("Fetching catalog page %s", url)
        try:
            resp = sess.get(url, headers=headers, timeout=10)
        except requests.RequestException as exc:
            logger.warning("Failed to fetch %s: %s", url, exc)
            break
        if resp.status_code != 200:
            break
        soup = BeautifulSoup(resp.text, 'html.parser')
        products = soup.select('.product-item')
        if not products:
            break
        for product in products:
            title_tag = product.select_one('div.title h3.title-container.product-titles')
            name = title_tag.get_text(strip=True) if title_tag else None

            price_tag = product.select_one('span.price span.woocommerce-Price-amount.amount bdi')
            price_text = price_tag.get_text(strip=True) if price_tag else None

            image_div = product.select_one('div.image.mosaic-block.bar')
            image_tag = image_div.select_one('img') if image_div else None
            image_url = image_tag['src'] if image_tag and image_tag.has_attr('src') else None

            form_tag = product.select_one('form.variations_form')
            weight: Optional[int] = None
            if form_tag and form_tag.has_attr('data-product_variations'):
                try:
                    variations = json.loads(str(form_tag['data-product_variations']))
                    if variations and isinstance(variations, list):
                        raw_weight = variations[0].get('attributes', {}).get('attribute_pa_ves')
                        if raw_weight:
                            match = re.search(r'(\d+)', raw_weight)
                            weight = int(match.group(1)) if match else None
                except Exception:
                    pass

            product_id = form_tag['data-product_id'] if form_tag and form_tag.has_attr('data-product_id') else None

            link_tag = product.select_one('a')
            link = link_tag['href'] if link_tag and link_tag.has_attr('href') else None

            category, subcategory, description = None, None, None
            if link and isinstance(link, str):
                try:
                    detail_resp = sess.get(link, headers=headers, timeout=10)
                    if detail_resp.status_code == 200:
                        detail_soup = BeautifulSoup(detail_resp.text, 'html.parser')
                        category, subcategory = extract_breadcrumbs(detail_soup)
                        desc_div = detail_soup.select_one('div#tab-description')
                        if desc_div:
                            description = clean_description(str(desc_div))
                    else:
                        logger.info("Detail page non-200 for %s: %s", link, detail_resp.status_code)
                except requests.RequestException as exc:
                    logger.info("Skip detail %s due to error: %s", link, exc)

            teas.append({
                'name': name,
                'price': price_text,
                'image_url': image_url,
                'category': category,
                'subcategory': subcategory,
                'description': description,
                'packaging': None,
                'link': link,
                'weight': weight,
                'product_id': product_id,
            })
        page += 1
        if page > max_pages:
            break
        time.sleep(0.7)  # politeness delay
    return teas


def _parse_price(price_text: Optional[str]) -> Optional[float]:
    if not price_text:
        return None
    s = price_text
    s = re.sub(r'^[^\d]*', '', s)
    s = s.replace('р.', '').replace('р', '').replace(',', '.')
    s = s.replace('\xa0', '').replace(' ', '').strip()
    if '-' in s:
        s = s.split('-')[0].strip()
    try:
        return float(s) if s else None
    except ValueError:
        return None


def update_database(teas: List[Dict[str, Any]]) -> None:
    from datetime import datetime

    session = SessionLocal()
    try:
        for tea in teas:
            product_id = tea.get('product_id')
            if not product_id:
                continue
            existing: Optional[Tea] = session.get(Tea, product_id)
            price = _parse_price(tea.get('price'))
            if existing is None:
                new_tea = Tea(
                    product_id=product_id,
                    name=tea.get('name'),
                    category=tea.get('category'),
                    subcategory=tea.get('subcategory'),
                    description=tea.get('description'),
                    price=price,
                    packaging=tea.get('packaging'),
                    image_url=tea.get('image_url'),
                    link=tea.get('link'),
                    weight=tea.get('weight'),
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow(),
                )
                session.add(new_tea)
            else:
                existing.name = tea.get('name')
                existing.category = tea.get('category')
                existing.subcategory = tea.get('subcategory')
                existing.description = tea.get('description')
                if price is not None:
                    existing.price = price
                existing.packaging = tea.get('packaging')
                existing.image_url = tea.get('image_url')
                existing.link = tea.get('link')
                existing.weight = tea.get('weight')
                existing.updated_at = datetime.utcnow()
        session.commit()
    finally:
        session.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-pages", type=int, default=1)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    items = parse_catalog(max_pages=args.max_pages)
    logger.info("Parsed %d items", len(items))
    if args.dry_run:
        return
    update_database(items)
    print(f"Upserted {len(items)} items")


if __name__ == "__main__":
    main()


