from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
#SQLALCHEMY_DATABASE_URL="mysql+pymysql://root:@localhost/product"

#SQLALCHEMY_DATABASE_URL="sqlite:///./todos.db"
SQLALCHEMY_DATABASE_URL = "sqlite:///./todosapp.db"
#SQLALCHEMY_DATABASE_URL="postgresql://postgres:123456@localhost/TodoApplicationDatabase"


engine = create_engine(SQLALCHEMY_DATABASE_URL,connect_args={'check_same_thread':False})
#engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base=declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()