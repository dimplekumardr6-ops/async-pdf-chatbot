from collections.abc import Callable, Iterator

from api.client import APIClient


def chat_with_document(
    client: APIClient,
    document_id: int,
    question: str,
    thread_id: str | None,
    on_thread_id: Callable[[str], None],
) -> Iterator[str]:
    payload = {
        "question": question,
        "document_id": document_id,
        "thread_id": thread_id,
    }
    return client.stream("/chat/", payload, on_thread_id=on_thread_id)
