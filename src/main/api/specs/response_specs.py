from http import HTTPStatus

from requests import Response


class ResponseSpecs:
    @staticmethod
    def response_ok(response: Response) -> None:
        assert response.status_code == HTTPStatus.OK, \
            f"Ожидали статус-код: {HTTPStatus.OK}, пришел статус код {response.status_code}"

    @staticmethod
    def response_created(response: Response) -> None:
        assert response.status_code == HTTPStatus.CREATED, \
            f"Ожидали статус-код: {HTTPStatus.CREATED}, пришел статус код {response.status_code}"

    @staticmethod
    def response_bad_request(response: Response) -> None:
        assert response.status_code == HTTPStatus.BAD_REQUEST, \
            f"Ожидали статус-код: {HTTPStatus.BAD_REQUEST}, пришел статус код {response.status_code}"

    @staticmethod
    def response_conflict(response: Response) -> None:
        assert response.status_code == HTTPStatus.CONFLICT, \
            f"Ожидали статус-код: {HTTPStatus.CONFLICT}, пришел статус код {response.status_code}"

    @staticmethod
    def response_unauthorized(response: Response) -> None:
        assert response.status_code == HTTPStatus.UNAUTHORIZED, \
            f"Ожидали статус-код: {HTTPStatus.UNAUTHORIZED}, пришел статус код {response.status_code}"

    @staticmethod
    def response_not_found(response: Response) -> None:
        assert response.status_code == HTTPStatus.NOT_FOUND, \
            f"Ожидали статус-код: {HTTPStatus.NOT_FOUND}, пришел статус код {response.status_code}"

    @staticmethod
    def response_forbidden(response: Response) -> None:
        assert response.status_code == HTTPStatus.FORBIDDEN, \
            f"Ожидали статус-код: {HTTPStatus.FORBIDDEN}, пришел статус код {response.status_code}"

    @staticmethod
    def response_unprocessable_entity(response: Response) -> None:
        assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY, \
            f"Ожидали статус-код: {HTTPStatus.UNPROCESSABLE_ENTITY}, пришел статус код {response.status_code}"
