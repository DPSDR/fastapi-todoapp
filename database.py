from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

SQLALCHEMY_DATABASE_URL = 'sqlite:///./todosapp.db'

# connect to postgresql server
# SQLALCHEMY_DATABASE_URL = 'postgresql://postgres:<db_password>@localhost/TodoApplicationDatabase'
# SQLALCHEMY_DATABASE_URL = 'postgresql://postgres:password@localhost/TodoApplicationDatabase'

# connect to mysql server
#SQLALCHEMY_DATABASE_URL = 'mysql+pymysqp://root:password@127.0.0.1:3306/database_name'
#SQLALCHEMY_DATABASE_URL = 'mysql+pymysql://root:password@127.0.0.1:3306/todoapplicationdatabase'


engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engine)

Base = declarative_base()