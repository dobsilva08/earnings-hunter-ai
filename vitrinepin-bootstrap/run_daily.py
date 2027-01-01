import os
from config import settings
from vitrinepin.db import init_db, RunLog, SessionLocal
from vitrinepin.meli import search_products
from vitrinepin.cli import main as cli_main

def run_daily():
    init_db()
    queries = [q.strip() for q in settings.product_queries.split(",") if q.strip()]
    if not queries:
        raise RuntimeError("PRODUCT_QUERIES nao contem consultas.")
    total = 0
    for query in queries:
        ids = search_products(query, limit=30)
        total += len(ids)
        print(f"Consulta {query!r}: {len(ids)} produtos.")
    print(f"Total coletado: {total}.")
    os.sys.argv = ["vitrinepin", "generate"]
    cli_main()
    os.sys.argv = ["vitrinepin", "publish", "--limit", str(settings.daily_limit)]
    cli_main()

if __name__ == "__main__":
    run_daily()
