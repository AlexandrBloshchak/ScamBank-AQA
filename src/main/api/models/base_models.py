from pydantic import BaseModel as BM, ConfigDict


class BaseModel(BM):
    model_config = ConfigDict(strict=True)