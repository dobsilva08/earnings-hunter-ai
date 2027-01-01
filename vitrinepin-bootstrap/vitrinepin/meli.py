import requests
from sqlalchemy import select
from .db import SessionLocal,Product,RunLog
from .scoring import score_product
from config import settings
API='https://api.mercadolibre.com'
def search_products(query:str,limit:int=30):
 params={'q':query,'limit':min(max(limit,1),50)}
 headers={'Authorization':f'Bearer {settings.meli_access_token}'} if settings.meli_access_token else {}
 response=requests.get(f'{API}/sites/{settings.site_id}/search',params=params,headers=headers,timeout=25)
 if response.status_code in (403,429): raise RuntimeError(f'Mercado Livre HTTP {response.status_code}; validar permissao/limite. Sem bypass.')
 response.raise_for_status(); payload=response.json(); ids=[]
 with SessionLocal() as db:
  for item in payload.get('results',[]):
   item_id=item.get('id')
   if not item_id: continue
   product=db.scalar(select(Product).where(Product.item_id==item_id))
   if product is None:
    product=Product(item_id=item_id,title=item.get('title','')[:300],price=str(item.get('price','')),image_url=item.get('thumbnail'),permalink=item.get('permalink',''),category=item.get('category_id'),score=score_product(item)); db.add(product)
   else:
    product.score=score_product(item)
    product.image_url=item.get('thumbnail') or product.image_url
    product.permalink=item.get('permalink') or product.permalink
    product.price=str(item.get('price','')) if item.get('price') is not None else product.price
   ids.append(item_id)
  db.add(RunLog(level='INFO',message=f'{len(ids)} produtos coletados para {query!r}')); db.commit()
 return ids
