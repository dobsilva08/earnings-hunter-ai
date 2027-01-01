import argparse
from datetime import datetime, time
from zoneinfo import ZoneInfo
from sqlalchemy import select, func
from config import settings
from .db import init_db, SessionLocal, Product, Pin
from .meli import search_products
from .creative import make_pin
from .pinterest import create_pin
from .affiliates import import_links, validate_affiliate_url

def local_day_start():
    now = datetime.now(ZoneInfo(settings.timezone))
    return datetime.combine(now.date(), time.min, tzinfo=ZoneInfo(settings.timezone)).astimezone(ZoneInfo("UTC")).replace(tzinfo=None)

def main():
    parser = argparse.ArgumentParser(prog="vitrinepin")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init-db")
    collect = sub.add_parser("collect")
    collect.add_argument("--query", required=True)
    collect.add_argument("--limit", type=int, default=30)
    imp = sub.add_parser("import-affiliates")
    imp.add_argument("csv")
    sub.add_parser("generate")
    pub = sub.add_parser("publish")
    pub.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()

    if args.cmd == "init-db":
        init_db()
        print("Banco inicializado.")
    elif args.cmd == "collect":
        init_db()
        print(f"Produtos coletados: {len(search_products(args.query, args.limit))}")
    elif args.cmd == "import-affiliates":
        init_db()
        print(f"Links importados: {import_links(args.csv)}")
    elif args.cmd == "generate":
        init_db()
        made = 0
        with SessionLocal() as db:
            products = db.scalars(select(Product).where(Product.score >= settings.min_score, Product.affiliate_url.is_not(None))).all()
            for product in products:
                path, digest = make_pin(product.item_id, product.title, product.price or "")
                exists = db.scalar(select(Pin.id).where(Pin.item_id == product.item_id, Pin.creative_hash == digest))
                if exists:
                    continue
                db.add(Pin(item_id=product.item_id, title=product.title[:100], description=product.title + ". Consulte detalhes e condicoes atuais.", image_path=path, creative_hash=digest))
                made += 1
            db.commit()
        print(f"Novos criativos preparados: {made}")
    elif args.cmd == "publish":
        init_db()
        if not settings.auto_publish:
            raise SystemExit("Publicacao bloqueada: AUTO_PUBLISH=false.")
        if not settings.pinterest_access_token or not settings.pinterest_board_id:
            raise SystemExit("Publicacao bloqueada: configure OAuth e PINTEREST_BOARD_ID.")
        with SessionLocal() as db:
            published_today = db.scalar(select(func.count()).select_from(Pin).where(Pin.status == "published", Pin.created_at >= local_day_start())) or 0
            remaining = max(0, settings.daily_limit - published_today)
            requested = min(max(0, args.limit), remaining)
            pins = db.scalars(select(Pin).where(Pin.status == "draft").order_by(Pin.id).limit(requested)).all()
            count = 0
            for pin in pins:
                product = db.scalar(select(Product).where(Product.item_id == pin.item_id))
                if not product or not product.affiliate_url or not validate_affiliate_url(product.affiliate_url):
                    pin.status = "blocked"
                    continue
                result = create_pin(settings.pinterest_board_id, pin.title, pin.description + " #publicidade #afiliado", product.affiliate_url, pin.image_path)
                pin.status = "published"
                pin.pinterest_pin_id = result.get("id")
                count += 1
            db.commit()
        print(f"Pins publicados: {count}; limite diario restante antes da execucao: {remaining}.")

if __name__ == "__main__":
    main()
