# Databricks notebook source
# MAGIC %md
# MAGIC # Parse Tea Catalog from teashop.by
# MAGIC 
# MAGIC Scrapes the teashop.by catalog and upserts results into `teabot.main.tea_catalog`.
# MAGIC 
# MAGIC **Schedule:** Daily (e.g., 03:00 UTC)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Configuration

# COMMAND ----------

CATALOG_NAME = "teabot"
SCHEMA_NAME = "main"

BASE_URL = "https://www.teashop.by/shop/"
MAX_PAGES = 2  # Increase for full crawl
REQUEST_TIMEOUT = 10
POLITENESS_DELAY_SECONDS = 0.7

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/123.0 Safari/537.36"
)

spark.sql(f"USE CATALOG {CATALOG_NAME}")
spark.sql(f"USE SCHEMA {SCHEMA_NAME}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Install Dependencies

# COMMAND ----------

# MAGIC %pip install requests beautifulsoup4 --quiet

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

# Re-import after restart
import hashlib
import json
import re
import time
from typing import Any, Dict, List, Optional

import requests
from bs4 import BeautifulSoup
import pandas as pd

CATALOG_NAME = "teabot"
SCHEMA_NAME = "main"
BASE_URL = "https://www.teashop.by/shop/"
MAX_PAGES = 2
REQUEST_TIMEOUT = 10
POLITENESS_DELAY_SECONDS = 0.7
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/123.0 Safari/537.36"
)

spark.sql(f"USE CATALOG {CATALOG_NAME}")
spark.sql(f"USE SCHEMA {SCHEMA_NAME}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Helpers

# COMMAND ----------

def clean_description(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.find_all(["div", "img"], class_="wp-caption alignnone"):
        tag.decompose()
    return soup.get_text(separator="\n", strip=True)


def extract_breadcrumbs(soup: BeautifulSoup) -> tuple[Optional[str], Optional[str]]:
    breadcrumbs = soup.select("ul.breadcrumbs li a")
    category = breadcrumbs[-2].get_text(strip=True) if len(breadcrumbs) >= 2 else None
    subcategory = breadcrumbs[-1].get_text(strip=True) if len(breadcrumbs) >= 1 else None
    return category, subcategory


def parse_price(price_text: Optional[str]) -> Optional[float]:
    if not price_text:
        return None
    s = re.sub(r"^[^\d]*", "", price_text)
    s = s.replace("р.", "").replace("р", "").replace(",", ".")
    s = s.replace("\xa0", "").replace(" ", "").strip()
    if "-" in s:
        s = s.split("-")[0].strip()
    try:
        return float(s) if s else None
    except ValueError:
        return None


def compute_content_hash(data: Dict[str, Any]) -> str:
    raw = "|".join(
        [
            str(data.get("name") or ""),
            str(data.get("description") or ""),
            str(data.get("price") or ""),
            str(data.get("category") or ""),
            str(data.get("subcategory") or ""),
        ]
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Parse Catalog

# COMMAND ----------

def parse_catalog(max_pages: int = 1) -> List[Dict[str, Any]]:
    session = requests.Session()
    headers = {
        "User-Agent": USER_AGENT,
        "Accept-Language": "ru,en;q=0.9",
    }

    teas: List[Dict[str, Any]] = []
    page = 1

    while True:
        url = BASE_URL if page == 1 else f"{BASE_URL}page/{page}/"
        print(f"Fetching catalog page: {url}")
        try:
            resp = session.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        except requests.RequestException as exc:
            print(f"⚠️ Failed to fetch {url}: {exc}")
            break

        if resp.status_code != 200:
            print(f"⚠️ Non-200 response: {resp.status_code}")
            break

        soup = BeautifulSoup(resp.text, "html.parser")
        products = soup.select(".product-item")
        if not products:
            break

        for product in products:
            title_tag = product.select_one("div.title h3.title-container.product-titles")
            name = title_tag.get_text(strip=True) if title_tag else None

            price_tag = product.select_one("span.price span.woocommerce-Price-amount.amount bdi")
            price_text = price_tag.get_text(strip=True) if price_tag else None
            price_value = parse_price(price_text)

            image_div = product.select_one("div.image.mosaic-block.bar")
            image_tag = image_div.select_one("img") if image_div else None
            image_url = image_tag["src"] if image_tag and image_tag.has_attr("src") else None

            form_tag = product.select_one("form.variations_form")
            weight = None
            if form_tag and form_tag.has_attr("data-product_variations"):
                try:
                    variations = json.loads(str(form_tag["data-product_variations"]))
                    if variations and isinstance(variations, list):
                        raw_weight = variations[0].get("attributes", {}).get("attribute_pa_ves")
                        if raw_weight:
                            match = re.search(r"(\d+)", raw_weight)
                            weight = match.group(1) if match else None
                except Exception:
                    pass

            product_id = form_tag["data-product_id"] if form_tag and form_tag.has_attr("data-product_id") else None

            link_tag = product.select_one("a")
            link = link_tag["href"] if link_tag and link_tag.has_attr("href") else None

            category, subcategory, description = None, None, None
            if link and isinstance(link, str):
                try:
                    detail_resp = session.get(link, headers=headers, timeout=REQUEST_TIMEOUT)
                    if detail_resp.status_code == 200:
                        detail_soup = BeautifulSoup(detail_resp.text, "html.parser")
                        category, subcategory = extract_breadcrumbs(detail_soup)
                        desc_div = detail_soup.select_one("div#tab-description")
                        if desc_div:
                            description = clean_description(str(desc_div))
                except requests.RequestException as exc:
                    print(f"Skip detail {link} due to error: {exc}")

            tea = {
                "product_id": product_id,
                "name": name,
                "category": category,
                "subcategory": subcategory,
                "description": description,
                "price": price_value,
                "currency": "BYN" if price_value is not None else None,
                "packaging": None,
                "weight": weight,
                "image_url": image_url,
                "link": link,
                "flavor_tags": None,
                "strength_level": None,
                "origin": None,
                "is_active": True,
            }
            tea["content_hash"] = compute_content_hash(tea)
            teas.append(tea)

        page += 1
        if page > max_pages:
            break
        time.sleep(POLITENESS_DELAY_SECONDS)

    return teas


items = parse_catalog(max_pages=MAX_PAGES)
print(f"✅ Parsed {len(items)} items")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Upsert to Delta Table

# COMMAND ----------

if not items:
    print("No items parsed, nothing to upsert")
else:
    # Convert to Spark DataFrame
    pdf = pd.DataFrame(items)
    df = spark.createDataFrame(pdf)
    df.createOrReplaceTempView("catalog_updates")

    spark.sql(
        """
        MERGE INTO tea_catalog AS t
        USING catalog_updates AS s
        ON t.product_id = s.product_id
        WHEN MATCHED THEN UPDATE SET
            t.name = s.name,
            t.category = s.category,
            t.subcategory = s.subcategory,
            t.description = s.description,
            t.price = s.price,
            t.currency = s.currency,
            t.packaging = s.packaging,
            t.weight = s.weight,
            t.image_url = s.image_url,
            t.link = s.link,
            t.flavor_tags = s.flavor_tags,
            t.strength_level = s.strength_level,
            t.origin = s.origin,
            t.is_active = s.is_active,
            t.content_hash = s.content_hash,
            t.updated_at = current_timestamp()
        WHEN NOT MATCHED THEN INSERT (
            product_id,
            name,
            category,
            subcategory,
            description,
            price,
            currency,
            packaging,
            weight,
            image_url,
            link,
            flavor_tags,
            strength_level,
            origin,
            is_active,
            content_hash,
            created_at,
            updated_at
        ) VALUES (
            s.product_id,
            s.name,
            s.category,
            s.subcategory,
            s.description,
            s.price,
            s.currency,
            s.packaging,
            s.weight,
            s.image_url,
            s.link,
            s.flavor_tags,
            s.strength_level,
            s.origin,
            s.is_active,
            s.content_hash,
            current_timestamp(),
            current_timestamp()
        )
        """
    )

    print("✅ Upserted catalog into tea_catalog")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Quick Check

# COMMAND ----------

display(spark.sql("SELECT category, COUNT(*) AS count FROM tea_catalog GROUP BY category ORDER BY count DESC"))

