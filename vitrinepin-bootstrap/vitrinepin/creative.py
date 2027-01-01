from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import hashlib,textwrap
OUT=Path('data/generated'); OUT.mkdir(parents=True,exist_ok=True)
def make_pin(item_id,title,price=''):
 img=Image.new('RGB',(1000,1500),'#f5f1e8'); draw=ImageDraw.Draw(img)
 try: big=ImageFont.truetype('DejaVuSans-Bold.ttf',74); small=ImageFont.truetype('DejaVuSans.ttf',42)
 except OSError: big=small=ImageFont.load_default()
 draw.rounded_rectangle((65,65,935,1435),radius=48,fill='white',outline='#d8cfc0',width=5); draw.text((115,150),'VITRINE PIN',fill='#8a5a36',font=small); y=430
 for line in textwrap.wrap(title[:110],width=19)[:5]: draw.text((115,y),line,fill='#222222',font=big); y+=105
 if price: draw.text((115,1120),f'Preco consultado: R$ {price}',fill='#555555',font=small)
 draw.text((115,1300),'Confira detalhes e condicoes',fill='#8a5a36',font=small)
 path=OUT/f'{item_id}.png'; img.save(path,optimize=True)
 return str(path),hashlib.sha256(path.read_bytes()).hexdigest()
