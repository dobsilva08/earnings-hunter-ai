import argparse
from sqlalchemy import select
from config import settings
from .db import init_db,SessionLocal,Product,Pin
from .meli import search_products
from .creative import make_pin
from .pinterest import create_pin
from .affiliates import import_links,validate_affiliate_url
def main():
 p=argparse.ArgumentParser(prog='vitrinepin'); sub=p.add_subparsers(dest='cmd',required=True)
 sub.add_parser('init-db'); c=sub.add_parser('collect'); c.add_argument('--query',required=True); c.add_argument('--limit',type=int,default=30)
 a=sub.add_parser('import-affiliates'); a.add_argument('csv'); sub.add_parser('generate')
 pub=sub.add_parser('publish'); pub.add_argument('--limit',type=int,default=5); args=p.parse_args()
 if args.cmd=='init-db': init_db(); print('Banco inicializado.')
 elif args.cmd=='collect': init_db(); print(f'Produtos coletados: {len(search_products(args.query,args.limit))}')
 elif args.cmd=='import-affiliates': init_db(); print(f'Links importados: {import_links(args.csv)}')
 elif args.cmd=='generate':
  init_db(); n=0
  with SessionLocal() as db:
   for x in db.scalars(select(Product).where(Product.score>=settings.min_score,Product.affiliate_url.is_not(None))).all():
    path,digest=make_pin(x.item_id,x.title,x.price or ''); db.add(Pin(item_id=x.item_id,title=x.title[:100],description=x.title+'. Consulte detalhes e condicoes atuais.',image_path=path,creative_hash=digest)); n+=1
   db.commit()
  print(f'Criativos preparados: {n}')
 elif args.cmd=='publish':
  init_db()
  if not settings.auto_publish: raise SystemExit('Publicacao bloqueada: AUTO_PUBLISH=false')
  with SessionLocal() as db:
   pins=db.scalars(select(Pin).where(Pin.status=='draft').limit(min(args.limit,settings.daily_limit))).all(); n=0
   for pin in pins:
    prod=db.scalar(select(Product).where(Product.item_id==pin.item_id))
    if not prod or not prod.affiliate_url or not validate_affiliate_url(prod.affiliate_url): pin.status='blocked'; continue
    result=create_pin(settings.pinterest_board_id,pin.title,pin.description+' #publicidade #afiliado',prod.affiliate_url,pin.image_path); pin.status='published'; pin.pinterest_pin_id=result.get('id'); n+=1
   db.commit()
  print(f'Pins publicados: {n}')
if __name__=='__main__': main()
