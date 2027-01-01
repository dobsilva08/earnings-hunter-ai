import csv
from urllib.parse import urlparse
from sqlalchemy import select
from .db import SessionLocal, Product, RunLog

def import_links(csv_path):
    updated = 0
    with open(csv_path, newline="", encoding="utf-8-sig") as file, SessionLocal() as db:
        for row in csv.DictReader(file):
            item_id = (row.get("item_id") or "").strip()
            url = (row.get("affiliate_url") or "").strip()
            if not item_id or not validate_affiliate_url(url):
                continue
            product = db.scalar(select(Product).where(Product.item_id == item_id))
            if product:
                product.affiliate_url = url
                product.affiliate_validated = False
                updated += 1
        db.add(RunLog(level="INFO", message=f"{updated} links importados; tracking deve ser confirmado na origem oficial"))
        db.commit()
    return updated

def validate_affiliate_url(url):
    try:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower().rstrip(".")
    except ValueError:
        return False
    allowed = ("mercadolivre.com.br", "mercadolibre.com")
    return parsed.scheme == "https" and any(host == domain or host.endswith("." + domain) for domain in allowed)
