import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine


def create_db_engine() -> Engine:
    load_dotenv()
    return create_engine(os.environ["SCAMBANK_DB_URL"])
