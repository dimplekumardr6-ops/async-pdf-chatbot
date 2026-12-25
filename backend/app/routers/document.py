
import uuid
from pathlib import Path

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException,
    status
)

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.dependencies import get_current_user
from app.database import get_db
from app.models.user import User
from app.models.document import Document

from fastapi import BackgroundTasks
from app.services.document_pipeline import process_document
from app.vectorstore.chroma import delete_document_chunks

document_router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 100 * 1024 * 1024  # 100 MB


# ---------------- UPLOAD DOCUMENT ----------------

@document_router.post("/upload")
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):

    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required"
        )

    # 1. Validate extension
    extension = Path(file.filename).suffix.lower()

    if extension not in [".pdf", ".docx", ".txt"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF, DOCX and TXT files are allowed"
        )

    # 2. Generate unique filename
    unique_filename = f"{uuid.uuid4()}{extension}"

    file_path = UPLOAD_DIR / unique_filename

    file_size = 0

    try:
        # 3. Save file in chunks and validate size
        with open(file_path, "wb") as uploaded_file:

            while True:
                chunk = await file.read(1024 * 1024)  # Read 1 MB

                if not chunk:
                    break

                file_size += len(chunk)

                if file_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                        detail="File size must not exceed 100 MB"
                    )

                uploaded_file.write(chunk)

        # 4. Create document metadata
        document = Document(
            user_id=current_user.id,
            filename=file.filename,
            file_path=str(file_path),
            status="pending"
        )

        # 5. Save metadata in MySQL
        db.add(document)

        await db.commit()
        await db.refresh(document)

        background_tasks.add_task(
            process_document,
            str(file_path),
            document.id,
            current_user.id
        )

        return {
            "message": "Document uploaded successfully",
            "document_id": document.id,
            "filename": document.filename,
            "stored_filename": unique_filename,
            "status": document.status,
            "user_id": current_user.id
        }

    except HTTPException:
        await db.rollback()

        file_path.unlink(missing_ok=True)

        raise

    except Exception as e:
        await db.rollback()

        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to upload document"
        ) from e

    finally:
        await file.close()


# ---------------- LIST DOCUMENTS ----------------

@document_router.get("/")
async def get_my_documents(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(Document).where(
            Document.user_id == current_user.id
        )
    )

    documents = result.scalars().all()

    return {
        "message": "Documents retrieved successfully",
        "documents": [
            {
                "document_id": doc.id,
                "filename": doc.filename,
                "status": doc.status,
                "created_at": doc.created_at
            }
            for doc in documents
        ]
    }


# ---------------- DELETE DOCUMENT ----------------

@document_router.delete("/{document_id}")
async def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):

    # 1. Find document belonging to current user
    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.user_id == current_user.id
        )
    )

    document = result.scalar_one_or_none()

    # 2. Check document existence
    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    # 3. Store file path before deleting database object
    file_path = Path(document.file_path)

    try:
    # 4. Delete chunks from ChromaDB
        delete_document_chunks(
            document_id=document.id,
            user_id=current_user.id
        )
    
        # 5. Delete metadata from MySQL
        await db.delete(document)
        await db.commit()

    except Exception as e:
        await db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to delete document"
        ) from e

    # 5. Delete physical file after database commit
    try:
        file_path.unlink(missing_ok=True)

    except OSError:
        # Database record is already deleted.
        # Log this error in a production application.
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document record deleted, but physical file cleanup failed"
        )

    return {
        "message": "Document deleted successfully",
        "document_id": document_id
    }
