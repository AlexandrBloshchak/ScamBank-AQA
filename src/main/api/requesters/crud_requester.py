import allure
import requests

from src.main.api.config import Config
from src.main.api.models.base_models import BaseModel
from src.main.api.requesters.http_requester import HttpRequester
from src.main.reporting.attachments import attach_http_details


class CrudRequester(HttpRequester):
    def post(self, model: BaseModel | None = None):
        with allure.step(f"Отправляем POST {self.endpoint.url}"):
            response = requests.post(
                url=f"{Config.fetch("base_url")}{self.endpoint.url}",
                headers=self.request_spec,
                json=model.model_dump(mode="json") if model is not None else None,
            )
            attach_http_details(response)
            self.response_spec(response)
            return response

    def delete(self, params: int):
        with allure.step(f"Отправляем DELETE {self.endpoint.url}/{params}"):
            response = requests.delete(
                url=f"{Config.fetch("base_url")}{self.endpoint.url}/{params}",
                headers=self.request_spec,
            )
            attach_http_details(response)
            self.response_spec(response)
            return response

    def get(self, params: int):
        with allure.step(f"Отправляем GET {self.endpoint.url}/{params}"):
            response = requests.get(
                url=f"{Config.fetch("base_url")}{self.endpoint.url}/{params}",
                headers=self.request_spec,
            )
            attach_http_details(response)
            self.response_spec(response)
            return response
