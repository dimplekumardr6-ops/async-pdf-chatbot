from collections.abc import Iterator, MutableMapping
from typing import Any, Callable

import httpx


class APIError(Exception):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class APIConnectionError(APIError):
    pass


class SessionExpiredError(APIError):
    pass


class APIClient:
    def __init__(
        self,
        base_url: str,
        session_state: MutableMapping[str, Any],
    ):
        self.base_url = base_url.rstrip("/")
        self.state = session_state

    @staticmethod
    def _error_detail(response: httpx.Response) -> str:
        try:
            detail = response.json().get("detail")
        except (ValueError, AttributeError):
            detail = None

        if isinstance(detail, list):
            messages = [
                str(item.get("msg", "Invalid input."))
                for item in detail
                if isinstance(item, dict)
            ]
            return "; ".join(messages) or "The request was invalid."
        if isinstance(detail, str) and detail:
            return detail
        return f"The backend returned an error ({response.status_code})."

    def _clear_authentication(self) -> None:
        self.state["authenticated"] = False
        self.state["access_token"] = None
        self.state["refresh_token"] = None
        self.state["current_user"] = None
        self.state["documents"] = []
        self.state["selected_document_id"] = None
        self.state["conversations"] = {}
        self.state["conversation_order"] = []
        self.state["active_conversation_id"] = None
        self.state["page"] = "Dashboard"

    def _refresh_after_unauthorized(self) -> None:
        refresh_token = self.state.get("refresh_token")
        if not refresh_token:
            self._clear_authentication()
            raise SessionExpiredError("Your session expired. Please sign in again.")

        try:
            response = httpx.post(
                f"{self.base_url}/auth/refresh",
                json={"refresh_token": refresh_token},
                timeout=30,
            )
        except httpx.RequestError as exc:
            self._clear_authentication()
            raise SessionExpiredError(
                "Your session could not be refreshed. Please sign in again."
            ) from exc

        if response.is_error:
            self._clear_authentication()
            raise SessionExpiredError("Your session expired. Please sign in again.")

        try:
            tokens = response.json()
            self.state["access_token"] = tokens["access_token"]
            self.state["refresh_token"] = tokens["refresh_token"]
        except (ValueError, KeyError, TypeError) as exc:
            self._clear_authentication()
            raise SessionExpiredError(
                "The backend returned an invalid refresh response."
            ) from exc

    def _headers(self, headers: dict[str, str] | None = None) -> dict[str, str]:
        result = dict(headers or {})
        access_token = self.state.get("access_token")
        if access_token:
            result["Authorization"] = f"Bearer {access_token}"
        return result

    def request(
        self,
        method: str,
        path: str,
        *,
        authenticated: bool = False,
        **kwargs: Any,
    ) -> httpx.Response:
        if authenticated and not self.state.get("access_token"):
            self._clear_authentication()
            raise SessionExpiredError("Please sign in to continue.")

        request_headers = self._headers(kwargs.pop("headers", None))

        try:
            response = httpx.request(
                method,
                f"{self.base_url}{path}",
                headers=request_headers,
                **kwargs,
            )
        except httpx.RequestError as exc:
            raise APIConnectionError(
                "Could not connect to the backend. Check the API address and try again."
            ) from exc

        if authenticated and response.status_code == 401:
            self._refresh_after_unauthorized()
            self._rewind_files(kwargs.get("files"))
            try:
                response = httpx.request(
                    method,
                    f"{self.base_url}{path}",
                    headers=self._headers(request_headers),
                    **kwargs,
                )
            except httpx.RequestError as exc:
                raise APIConnectionError(
                    "Could not connect to the backend. Please try again."
                ) from exc

            if response.status_code == 401:
                self._clear_authentication()
                raise SessionExpiredError("Your session expired. Please sign in again.")

        if response.is_error:
            raise APIError(self._error_detail(response), response.status_code)
        return response

    @staticmethod
    def _rewind_files(files: Any) -> None:
        if not isinstance(files, dict):
            return
        for file_value in files.values():
            if isinstance(file_value, tuple) and len(file_value) >= 2:
                file_object = file_value[1]
            else:
                file_object = file_value
            seek = getattr(file_object, "seek", None)
            if callable(seek):
                seek(0)

    def json(
        self,
        method: str,
        path: str,
        *,
        authenticated: bool = False,
        **kwargs: Any,
    ) -> Any:
        return self.request(
            method,
            path,
            authenticated=authenticated,
            **kwargs,
        ).json()

    def stream(
        self,
        path: str,
        payload: dict[str, Any],
        *,
        on_thread_id: Callable[[str], None],
    ) -> Iterator[str]:
        if not self.state.get("access_token"):
            self._clear_authentication()
            raise SessionExpiredError("Please sign in to continue.")

        for attempt in range(2):
            headers = self._headers()
            try:
                with httpx.stream(
                    "POST",
                    f"{self.base_url}{path}",
                    json=payload,
                    headers=headers,
                    timeout=httpx.Timeout(120),
                ) as response:
                    if response.status_code == 401 and attempt == 0:
                        self._refresh_after_unauthorized()
                        continue
                    if response.status_code == 401:
                        self._clear_authentication()
                        raise SessionExpiredError(
                            "Your session expired. Please sign in again."
                        )
                    if response.is_error:
                        response.read()
                        raise APIError(
                            self._error_detail(response),
                            response.status_code,
                        )

                    thread_id = response.headers.get("X-Thread-ID")
                    if not thread_id:
                        raise APIError(
                            "The backend did not return a conversation ID."
                        )
                    on_thread_id(thread_id)

                    try:
                        for chunk in response.iter_text():
                            if chunk:
                                yield chunk
                    except httpx.RequestError as exc:
                        raise APIConnectionError(
                            "The answer stream was interrupted. The partial answer "
                            "has been kept."
                        ) from exc
                    return
            except httpx.RequestError as exc:
                raise APIConnectionError(
                    "Could not connect to the backend. Please try again."
                ) from exc

        raise SessionExpiredError("Your session expired. Please sign in again.")
