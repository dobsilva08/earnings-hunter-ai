import os
from datetime import datetime, timezone
from sqlalchemy import create_engine, String, Integer, DateTime, Text, Boolean, UniqueConstraint, inspect, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from config import settings
if settings.database_url:
 engine=create_engine(settings.database_url, future=True, pool_pre_ping=True)
else:
 os.makedirs(os.path.dirname(settings.database_path) or '.', exist_ok=True)
 engine=create_engine(f'sqlite:///{settings.database_path}',future=True)
SessionLocal=sessionmaker(bind=engine,expire_on_commit=False)
class Base(DeclarativeBase): pass
class Product(Base):
 __tablename__='products'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 item_id:Mapped[str]=mapped_column(String(40),unique=True,index=True)
 title:Mapped[str]=mapped_column(String(300))
 price:Mapped[str|None]=mapped_column(String(40),nullable=True)
 image_url:Mapped[str|None]=mapped_column(Text,nullable=True)
 permalink:Mapped[str]=mapped_column(Text)
 category:Mapped[str|None]=mapped_column(String(120),nullable=True)
 score:Mapped[int]=mapped_column(Integer,default=0)
 affiliate_url:Mapped[str|None]=mapped_column(Text,nullable=True)
 affiliate_validated:Mapped[bool]=mapped_column(Boolean,default=False)
 created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class Pin(Base):
 __tablename__='pins'
 __table_args__=(UniqueConstraint('item_id','creative_hash',name='uq_product_creative'),)
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 item_id:Mapped[str]=mapped_column(String(40),index=True)
 title:Mapped[str]=mapped_column(String(100))
 description:Mapped[str]=mapped_column(Text)
 image_path:Mapped[str]=mapped_column(Text)
 creative_hash:Mapped[str]=mapped_column(String(64))
 status:Mapped[str]=mapped_column(String(30),default='draft')
 pinterest_pin_id:Mapped[str|None]=mapped_column(String(100),nullable=True)
 publish_started_at:Mapped[datetime|None]=mapped_column(DateTime,nullable=True)
 published_at:Mapped[datetime|None]=mapped_column(DateTime,nullable=True)
 created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class RunLog(Base):
 __tablename__='run_logs'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 level:Mapped[str]=mapped_column(String(20))
 message:Mapped[str]=mapped_column(Text)
 created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
def init_db():
 Base.metadata.create_all(engine)
 # Lightweight SQLite migration for databases created by earlier releases.
 columns={c['name'] for c in inspect(engine).get_columns('pins')}
 with engine.begin() as conn:
  if 'publish_started_at' not in columns:
   conn.execute(text('ALTER TABLE pins ADD COLUMN publish_started_at DATETIME'))
  if 'published_at' not in columns:
   conn.execute(text('ALTER TABLE pins ADD COLUMN published_at DATETIME'))
