from collections.abc import Callable

from requests import Response

from src.main.api.requesters.endepont import Endepoint


class HttpRequester:
    def __init__(self, request_spec: dict[str, str], endpoint: Endepoint, response_spec: Callable[[Response], None],):
        self.request_spec = request_spec
        self.endpoint = endpoint
        self.response_spec = response_spec
