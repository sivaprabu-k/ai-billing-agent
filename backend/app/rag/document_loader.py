import pymupdf
from docx import Document

def extract_pdf_text(file_path: str) -> list[dict]:
    """
    Extract text from a PDF file page by page.

    Returns:
        A list containing extracted text and its page number.
    """
    extracted_pages = []

    with pymupdf.open(file_path) as document:
        for page_number, page in enumerate(document, start=1):
            content = page.get_text("text").strip()

            if not content:
                continue

            extracted_pages.append({
                "content": content,
                "page_number": page_number,
                "metadata": {
                    "source": file_path,
                    "file_type": "pdf"
                }
            })

    return extracted_pages


def extract_docx_text(file_path: str) -> list[dict]:
    """
    Extract text from a DOCX file.

    Extracts paragraphs and tables while preserving their document order.
    """
    document = Document(file_path)
    extracted_content = []

    for paragraph in document.paragraphs:
        content = paragraph.text.strip()

        if content:
            extracted_content.append({
                "content": content,
                "page_number": None,
                "metadata": {
                    "source": file_path,
                    "file_type": "docx"
                }
            })

    for table in document.tables:
        for row in table.rows:
            row_content = " | ".join(
                cell.text.strip() for cell in row.cells
            )

            if row_content.strip():
                extracted_content.append({
                    "content": row_content,
                    "page_number": None,
                    "metadata": {
                        "source": file_path,
                        "file_type": "docx",
                        "content_type": "table"
                    }
                })

    return extracted_content
