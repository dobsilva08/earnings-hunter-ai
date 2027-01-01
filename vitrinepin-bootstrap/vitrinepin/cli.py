import argparse
from datetime import datetime, time, timezone
from zoneinfo import ZoneInfo
from sqlalchemy import select, func, or_
from config import settings
from .db import init_db, SessionLocal, Product, Pin, RunLog
from .meli import search_products
from .creative import make_pin
from .pinterest import create_pin
from .affiliates import import_links, validate_affiliate_url


def utc_now_naive():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def local_day_start():
    zone = ZoneInfo(settings.timezone)
    now = datetime.now(zone)
    return datetime.combine(now.date(), time.min, tzinfo=zone).astimezone(ZoneInfo("UTC")).replace(tzinfo=None)


def main():
    parser = argparse.ArgumentParser(prog="vitrinepin")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init-db")
    collect = sub.add_parser("collect")
    collect.add_argument("--query", required=True)
    collect.add_argument("--limit", type=int, default=30)
    imp = sub.add_parser("import-affiliates")
    imp.add_argument("csv")
    approve = sub.add_parser("approve-affiliates")
    approve.add_argument("--confirm-official-links", action="store_true")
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
    elif args.cmd == "approve-affiliates":
        init_db()
        if not args.confirm_official_links:
            raise SystemExit("Acao bloqueada. Revise os links no painel do programa oficial e confirme com --confirm-official-links.")
        approved = 0
        with SessionLocal() as db:
            products = db.scalars(select(Product).where(Product.affiliate_url.is_not(None))).all()
            for product in products:
                if validate_affiliate_url(product.affiliate_url):
                    product.affiliate_validated = True
                    approved += 1
            db.add(RunLog(level="WARNING", message=f"{approved} links aprovados mediante confirmacao explicita de origem oficial pelo operador."))
            db.commit()
        print(f"Links aprovados: {approved}. Confirme que cada URL foi gerada pelo programa oficial de afiliados.")
    elif args.cmd == "generate":
        init_db()
        made = 0
        with SessionLocal() as db:
            products = db.scalars(select(Product).where(Product.score >= settings.min_score, Product.affiliate_url.is_not(None), Product.affiliate_validated.is_(True))).all()
            for product in products:
                path, digest = make_pin(product.item_id, product.title, product.price or "", product.image_url)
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
            day_start = local_day_start()
            attempted_today = db.scalar(
                select(func.count()).select_from(Pin).where(
                    or_(
                        Pin.published_at >= day_start,
                        Pin.publish_started_at >= day_start
                    )
                )
            ) or 0
            remaining = max(0, settings.daily_limit - attempted_today)
            requested = min(max(0, args.limit), remaining)
            pins = db.scalars(select(Pin).where(Pin.status == "draft").order_by(Pin.id).limit(requested)).all()
            count = 0
            for pin in pins:
                product = db.scalar(select(Product).where(Product.item_id == pin.item_id))
                if not product or not product.affiliate_url or not product.affiliate_validated or not validate_affiliate_url(product.affiliate_url):
                    pin.status = "blocked"
                    db.add(RunLog(level="WARNING", message=f"Pin {pin.id} bloqueado: link afiliado ausente ou nao validado."))
                    db.commit()
                    continue

                # Persist the reservation before the external request. If the process
                # stops or the request times out, this item is not retried blindly.
                pin.status = "publishing"
                pin.publish_started_at = utc_now_naive()
                db.commit()
                try:
                    result = create_pin(settings.pinterest_board_id, pin.title, pin.description + " #publicidade #afiliado", product.affiliate_url, pin.image_path)
                    pin.status = "published"
                    pin.pinterest_pin_id = result.get("id")
                    pin.published_at = utc_now_naive()
                    db.add(RunLog(level="INFO", message=f"Pin {pin.id} publicado; Pinterest ID={pin.pinterest_pin_id or 'nao retornado'}."))
                    count += 1
                    db.commit()
                except Exception as exc:
                    pin.status = "uncertain"
                    db.add(RunLog(level="ERROR", message=f"Pin {pin.id} com resultado incerto; nao sera reenviado automaticamente: {type(exc).__name__}: {exc}"))
                    db.commit()
                    print(f"Publicacao interrompida no Pin {pin.id}: resultado incerto; revisar no Pinterest antes de qualquer nova tentativa.")
                    break
        print(f"Pins publicados: {count}; tentativas contabilizadas hoje antes da execucao: {attempted_today}; limite diario: {settings.daily_limit}.")


if __name__ == "__main__":
    main()
