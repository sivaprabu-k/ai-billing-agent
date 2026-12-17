from docx import Document
import pymupdf
from app.rag.document_loader import (
    extract_pdf_text,
    extract_docx_text,
)


def test_extract_pdf_text(tmp_path):
    pdf_path = tmp_path / "sample_policy.pdf"

    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text((50, 50), "Refunds are allowed within 30 days.")
    pdf.save(pdf_path)
    pdf.close()

    result = extract_pdf_text(str(pdf_path))

    assert len(result) == 1
    assert result[0]["content"] == (
        "Refunds are allowed within 30 days."
    )
    assert result[0]["page_number"] == 1
    assert result[0]["metadata"]["file_type"] == "pdf"


def test_extract_docx_text(tmp_path):
    docx_path = tmp_path / "sample_policy.docx"

    document = Document()
    document.add_paragraph("Refund Policy")
    document.add_paragraph("Refunds are allowed within 30 days.")

    table = document.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Plan"
    table.rows[0].cells[1].text = "Refund Period"

    document.save(docx_path)

    result = extract_docx_text(str(docx_path))

    assert len(result) == 3
    assert result[0]["content"] == "Refund Policy"
    assert result[1]["content"] == (
        "Refunds are allowed within 30 days."
    )
    assert result[2]["content"] == "Plan | Refund Period"
    assert result[2]["metadata"]["content_type"] == "table"
    assert result[0]["page_number"] is None
