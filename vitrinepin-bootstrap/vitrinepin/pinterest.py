import base64,requests
from config import settings
API='https://api.pinterest.com/v5'
def create_pin(board_id,title,description,link,image_path):
 if not settings.pinterest_access_token: raise RuntimeError('PINTEREST_ACCESS_TOKEN nao configurado')
 if not board_id: raise RuntimeError('PINTEREST_BOARD_ID nao configurado')
 if not link.startswith('https://'): raise ValueError('Destino HTTPS obrigatorio')
 with open(image_path,'rb') as f: data=base64.b64encode(f.read()).decode('ascii')
 payload={'board_id':board_id,'title':title[:100],'description':description[:800],'link':link,'media_source':{'source_type':'image_base64','content_type':'image/png','data':data}}
 r=requests.post(f'{API}/pins',json=payload,headers={'Authorization':f'Bearer {settings.pinterest_access_token}'},timeout=45); r.raise_for_status(); return r.json()
