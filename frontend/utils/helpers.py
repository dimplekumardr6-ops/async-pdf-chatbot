import re
from typing import Any


PASSWORD_PATTERN = re.compile(
    r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)"
    r"(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,15}$"
)


def valid_password(password: str) -> bool:
    return PASSWORD_PATTERN.fullmatch(password) is not None


def format_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.1f} MB"


def document_label(document: dict[str, Any]) -> str:
    return f"{document['filename']} · {document['status']}"
