from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "mysql+pymysql://root:Password#Error1511@localhost/loops_and_layer"

engine = create_engine(DATABASE_URL)
Session= sessionmaker(bind=engine)
Base = declarative_base()