from typing import Any

import requests

from frontend.config import API_BASE_URL, REQUEST_TIMEOUT


class ApiClient:
    def __init__(self) -> None:
        self.token = ""

    def login(self, email: str, password: str) -> str:
        response = requests.post(
            f"{API_BASE_URL}/auth/login",
            json={"email": email, "password": password},
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        self.token = str(response.json()["access_token"])
        return self.token

    def register(self, data: dict[str, str]) -> str:
        response = requests.post(
            f"{API_BASE_URL}/auth/register",
            json=data,
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        self.token = str(response.json()["access_token"])
        return self.token

    def profile(self) -> dict[str, Any]:
        response = requests.get(
            f"{API_BASE_URL}/users/me",
            headers={"Authorization": f"Bearer {self.token}"},
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        return response.json()

    def clear_session(self) -> None:
        self.token = ""


def friendly_error(error: Exception) -> str:
    if isinstance(error, requests.Timeout):
        return "La API tardó demasiado en responder."
    if isinstance(error, requests.ConnectionError):
        return "No se pudo conectar con la API."
    if isinstance(error, requests.HTTPError):
        try:
            body = error.response.json()
            return str(body.get("detail") or f"Error HTTP {error.response.status_code}")
        except ValueError:
            return f"Error HTTP {error.response.status_code}"
    return str(error) or "Ocurrió un error inesperado."
