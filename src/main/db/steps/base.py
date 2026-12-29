from typing import Any

from sqlalchemy.engine import Connection
from sqlalchemy.sql import Select

from src.main.reporting.attachments import attach_sql_details


class BaseDbSteps:
    def __init__(self, connection: Connection) -> None:
        self.connection = connection

    def fetch_one_value(self, query: Select[Any]) -> Any:
        attach_sql_details(query)
        return self.connection.execute(query).scalar()
