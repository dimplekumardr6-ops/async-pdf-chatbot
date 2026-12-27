
import asyncio
import re
from pathlib import Path

import pymupdf
from docx import Document

from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader
)

from langchain_text_splitters import RecursiveCharacterTextSplitter


# --------------------------------
# 1. Document text extraction
# --------------------------------

def _extract_document_text_sync(file_path: str) -> str:

    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        loader = PyPDFLoader(file_path)

    elif extension == ".docx":
        loader = Docx2txtLoader(file_path)

    elif extension == ".txt":
        loader = TextLoader(file_path, encoding="utf-8")

    else:
        raise ValueError("Unsupported document format")

    documents = loader.load()

    text = "\n".join(
        document.page_content for document in documents
    )

    if not text.strip():
        raise ValueError("Document contains no readable text")

    return text


async def extract_document_text(file_path: str) -> str:

    return await asyncio.to_thread(
        _extract_document_text_sync,
        file_path
    )


# --------------------------------
# 2. Document text splitting
# --------------------------------

def split_document_text(text: str) -> list[str]:

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=200
    )

    chunks = text_splitter.split_text(text)

    return chunks


# --------------------------------
# 3. PDF hyperlink extraction
# --------------------------------

def extract_pdf_links(file_path: str) -> list[str]:

    pdf = pymupdf.open(file_path)

    try:
        links = []

        for page in pdf:

            for link in page.get_links():

                url = link.get("uri")

                if url and url.startswith(("http://", "https://")):
                    links.append(url)

        return list(dict.fromkeys(links))

    finally:
        pdf.close()


# --------------------------------
# 4. DOCX hyperlink extraction
# --------------------------------

def extract_docx_links(file_path: str) -> list[str]:

    doc = Document(file_path)

    links = []

    for relationship in doc.part.rels.values():

        if relationship.reltype.endswith("/hyperlink"):

            url = relationship.target_ref

            if url.startswith(("http://", "https://")):
                links.append(url)

    return list(dict.fromkeys(links))


# --------------------------------
# 5. TXT URL extraction
# --------------------------------

def extract_txt_links(file_path: str) -> list[str]:

    text = Path(file_path).read_text(encoding="utf-8")

    pattern = r"https?://[^\s<>\"']+"

    links = re.findall(pattern, text)

    return list(dict.fromkeys(links))


# --------------------------------
# 6. Common hyperlink extraction
# --------------------------------

def _extract_document_links_sync(file_path: str) -> list[str]:

    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        return extract_pdf_links(file_path)

    elif extension == ".docx":
        return extract_docx_links(file_path)

    elif extension == ".txt":
        return extract_txt_links(file_path)

    else:
        raise ValueError("Unsupported document format")


async def extract_document_links(file_path: str) -> list[str]:

    return await asyncio.to_thread(
        _extract_document_links_sync,
        file_path
    )
