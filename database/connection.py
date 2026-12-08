
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from config.settings import (
    DB_HOST,
    DB_PORT,
    DB_NAME,
    DB_USER,
    DB_PASSWORD
)


# Create database connection URL
database_url = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)


# Create SQLAlchemy engine
engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_recycle=3600
)


def test_connection():

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT DATABASE()")
            )

            database_name = result.scalar()

            print("MySQL Connected Successfully")

            print("Connected Database:", database_name)

            return True

    except Exception as e:

        print("MySQL Connection Failed")

        print("Error:", e)

        return False


def get_engine():

    return engine
