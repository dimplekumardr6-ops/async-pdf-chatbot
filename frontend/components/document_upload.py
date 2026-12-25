import streamlit as st

from api.client import APIClient, APIError, SessionExpiredError
from api.document_api import delete_document, upload_document
from utils.helpers import format_size
from utils.session import remove_document_conversations


MAX_FILE_SIZE = 100 * 1024 * 1024
ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}


def render_documents(client: APIClient, documents: list[dict]) -> None:
    st.title("Documents")
    st.caption("Upload and manage your PDF, DOCX, and TXT files.")

    uploaded_file = st.file_uploader(
        "Drop a file here or browse",
        type=sorted(ALLOWED_EXTENSIONS),
        accept_multiple_files=False,
        help="Maximum file size: 100 MB.",
    )
    if uploaded_file is not None:
        st.caption(f"{uploaded_file.name} · {format_size(uploaded_file.size)}")
        if uploaded_file.size > MAX_FILE_SIZE:
            st.error("Files must be 100 MB or smaller.")
        elif st.button("Upload document", type="primary"):
            try:
                with st.spinner("Uploading document…"):
                    result = upload_document(client, uploaded_file)
                st.success(result.get("message", "Document uploaded."))
                st.info(
                    f"{result.get('filename', uploaded_file.name)} "
                    f"· Processing status: {result.get('status', 'unknown')}"
                )
                st.caption(
                    "Processing runs in the background. Refresh the list to "
                    "check its status."
                )
                st.rerun()
            except SessionExpiredError:
                st.session_state.auth_notice = (
                    "Your session expired. Please sign in again."
                )
                st.rerun()
            except APIError as exc:
                st.error(f"Upload failed: {exc.message}")

    st.divider()
    heading, refresh_column = st.columns([4, 1])
    with heading:
        st.subheader("Your files")
    with refresh_column:
        if st.button("Refresh", use_container_width=True):
            st.rerun()

    if not documents:
        st.info("No documents uploaded yet.")
        return

    for document in documents:
        with st.container(border=True):
            details, action = st.columns([5, 1])
            with details:
                st.markdown(f"**{document['filename']}**")
                st.caption(
                    f"Status: {document['status']} · "
                    f"Uploaded: {document.get('created_at', '—')}"
                )
                if document["status"] == "failed":
                    st.warning(
                        "Processing failed. Check that the file contains "
                        "readable text, then upload it again."
                    )
            with action:
                if st.button(
                    "Delete",
                    key=f"delete_document_{document['document_id']}",
                    use_container_width=True,
                ):
                    try:
                        delete_document(client, document["document_id"])
                        remove_document_conversations(document["document_id"])
                        st.success("Document deleted.")
                        st.rerun()
                    except SessionExpiredError:
                        st.session_state.auth_notice = (
                            "Your session expired. Please sign in again."
                        )
                        st.rerun()
                    except APIError as exc:
                        st.error(f"Could not delete document: {exc.message}")
