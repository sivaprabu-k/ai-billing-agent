from pathlib import Path
from sqlalchemy.orm import Session
from app.rag.document_loader import extract_pdf_text, extract_docx_text
from app.rag.chunker import chunk_text
from app.rag.embedding_service import generate_embeddings
from app.services.policy_document_service import save_policy_document


def ingest_policy_document(
    db: Session,
    file_path: str,
    document_name: str,
    category: str,
    version: str = "1",
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
):
    """
    Extract, chunk, embed, and store a policy document.
    """

    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Document not found: {file_path}")

    file_type = path.suffix.lower().lstrip(".")

    if file_type == "pdf":
        extracted_content = extract_pdf_text(file_path)

    elif file_type == "docx":
        extracted_content = extract_docx_text(file_path)

    else:
        raise ValueError("Only PDF and DOCX files are supported")

    if not extracted_content:
        raise ValueError("No extractable text found in the document")

    chunks = chunk_text(
        extracted_content,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )

    if not chunks:
        raise ValueError("No chunks generated from the document")

    embeddings = generate_embeddings(
        [chunk["content"] for chunk in chunks]
    )

    document_data = {
        "document_name": document_name,
        "original_filename": path.name,
        "file_type": file_type,
        "file_path": str(path),
        "category": category,
        "version": version,
        "status": "Indexed",
    }

    return save_policy_document(
        db=db,
        document_data=document_data,
        chunks=chunks,
        embeddings=embeddings,
    )
