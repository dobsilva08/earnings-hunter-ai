import streamlit as st
from sqlalchemy import select,func
from config import settings
from vitrinepin.db import init_db,SessionLocal,Product,Pin,RunLog
st.set_page_config(page_title='VitrinePin Autopilot',page_icon='📌',layout='wide'); init_db()
st.title('VitrinePin Autopilot'); st.caption(f'Perfil: {settings.profile_handle} · Meta: {settings.daily_limit} Pins/dia · {settings.timezone}')
with SessionLocal() as db:
 products=db.scalar(select(func.count()).select_from(Product)) or 0; creatives=db.scalar(select(func.count()).select_from(Pin)) or 0; published=db.scalar(select(func.count()).select_from(Pin).where(Pin.status=='published')) or 0
c1,c2,c3=st.columns(3); c1.metric('Produtos',products); c2.metric('Criativos',creatives); c3.metric('Publicados',published)
st.warning('Publicacao bloqueada ate configurar OAuth, painel e links oficiais de afiliado.')
with SessionLocal() as db:
 rows=db.scalars(select(Product).order_by(Product.score.desc()).limit(100)).all(); st.subheader('Produtos'); st.dataframe([{'ID':x.item_id,'Produto':x.title,'Preco':x.price,'Score':x.score,'Tem link afiliado':bool(x.affiliate_url)} for x in rows],use_container_width=True)
 logs=db.scalars(select(RunLog).order_by(RunLog.id.desc()).limit(25)).all(); st.subheader('Logs'); st.dataframe([{'Nivel':x.level,'Mensagem':x.message,'Data':str(x.created_at)} for x in logs],use_container_width=True)
