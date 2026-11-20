from pathlib import Path

from app.services.document_service import extract_text


test_file = Path("cl.pdf")

if not test_file.exists():
    print("Please place a test_cv.pdf in the backend directory.")
else:
    file_bytes = test_file.read_bytes()

    extracted_text = extract_text(
        filename=test_file.name,
        file_bytes=file_bytes,
    )

    print("Document processed successfully!")
    print("\nExtracted text:")
    print(extracted_text)