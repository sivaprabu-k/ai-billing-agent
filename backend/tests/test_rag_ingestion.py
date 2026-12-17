from unittest.mock import patch, MagicMock
import pytest
from app.rag.ingestion import ingest_policy_document
from app.rag.embedding_service import EMBEDDING_DIMENSION


@pytest.fixture
def mock_db():
    return MagicMock()


@pytest.fixture
def mock_extracted_content():
    return [
        {
            "content": "Refunds are allowed within 30 days.",
            "page_number": 1,
            "metadata": {"file_type": "pdf"},
        }
    ]


@patch("app.rag.ingestion.save_policy_document")
@patch("app.rag.ingestion.generate_embeddings")
@patch("app.rag.ingestion.extract_pdf_text")
def test_ingest_pdf_success(
    mock_extract,
    mock_embeddings,
    mock_save,
    mock_db,
    tmp_path,
    mock_extracted_content,
):
    file_path = tmp_path / "refund_policy.pdf"
    file_path.touch()

    mock_extract.return_value = mock_extracted_content
    mock_embeddings.return_value = [
        [0.1] * EMBEDDING_DIMENSION
    ]

    expected_document = MagicMock()
    expected_document.id = 1
    mock_save.return_value = expected_document

    result = ingest_policy_document(
        db=mock_db,
        file_path=str(file_path),
        document_name="Refund Policy",
        category="Refund",
    )

    assert result.id == 1
    mock_extract.assert_called_once()
    mock_embeddings.assert_called_once()
    mock_save.assert_called_once()


@patch("app.rag.ingestion.save_policy_document")
@patch("app.rag.ingestion.generate_embeddings")
@patch("app.rag.ingestion.extract_docx_text")
def test_ingest_docx_success(
    mock_extract,
    mock_embeddings,
    mock_save,
    mock_db,
    tmp_path,
    mock_extracted_content,
):
    file_path = tmp_path / "refund_policy.docx"
    file_path.touch()

    mock_extract.return_value = mock_extracted_content
    mock_embeddings.return_value = [
        [0.1] * EMBEDDING_DIMENSION
    ]

    expected_document = MagicMock()
    expected_document.id = 2
    mock_save.return_value = expected_document

    result = ingest_policy_document(
        db=mock_db,
        file_path=str(file_path),
        document_name="Refund Policy",
        category="Refund",
    )

    assert result.id == 2
    mock_extract.assert_called_once()
    mock_embeddings.assert_called_once()
    mock_save.assert_called_once()


def test_ingest_missing_file(mock_db, tmp_path):
    file_path = tmp_path / "missing.pdf"

    with pytest.raises(FileNotFoundError):
        ingest_policy_document(
            db=mock_db,
            file_path=str(file_path),
            document_name="Missing Policy",
            category="Refund",
        )


def test_ingest_unsupported_file_type(mock_db, tmp_path):
    file_path = tmp_path / "policy.txt"
    file_path.touch()

    with pytest.raises(ValueError, match="Only PDF and DOCX"):
        ingest_policy_document(
            db=mock_db,
            file_path=str(file_path),
            document_name="Policy",
            category="Refund",
        )


@patch("app.rag.ingestion.extract_pdf_text")
def test_ingest_empty_document(
    mock_extract,
    mock_db,
    tmp_path,
):
    file_path = tmp_path / "empty.pdf"
    file_path.touch()

    mock_extract.return_value = []

    with pytest.raises(ValueError, match="No extractable text"):
        ingest_policy_document(
            db=mock_db,
            file_path=str(file_path),
            document_name="Empty Policy",
            category="Refund",
        )
