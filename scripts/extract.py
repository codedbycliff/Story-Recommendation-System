from ebooklib import epub, ITEM_DOCUMENT
from bs4 import BeautifulSoup
import fitz
import os


# =====================================================
# PROJECT PATHS
# =====================================================

project_root = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

dataset_folder = os.path.join(
    project_root,
    "dataset"
)

extracted_folder = os.path.join(
    project_root,
    "extracted"
)

os.makedirs(extracted_folder, exist_ok=True)


# =====================================================
# EPUB EXTRACTION
# =====================================================

def extract_epub(file_path):

    book = epub.read_epub(file_path)

    title = None
    author = None
    language = None

    # -----------------------------
    # Metadata
    # -----------------------------

    try:
        metadata = book.get_metadata("DC", "title")

        if metadata:
            title = metadata[0][0].strip()

    except Exception:
        pass

    try:
        metadata = book.get_metadata("DC", "creator")

        if metadata:
            author = metadata[0][0].strip()

    except Exception:
        pass

    try:
        metadata = book.get_metadata("DC", "language")

        if metadata:
            language = metadata[0][0].strip()

    except Exception:
        pass

    # -----------------------------
    # Story Text
    # -----------------------------

    story_text = ""

    for item in book.get_items():

        if item.get_type() == ITEM_DOCUMENT:

            soup = BeautifulSoup(
                item.get_content(),
                "html.parser"
            )

            text = soup.get_text(
                separator=" ",
                strip=True
            )

            if text:
                story_text += text + "\n\n"

    return {
        "title": title,
        "author": author,
        "language": language,
        "text": story_text.strip()
    }


# =====================================================
# PDF EXTRACTION
# =====================================================

def extract_pdf(file_path):

    document = fitz.open(file_path)

    story_text = ""

    for page in document:

        text = page.get_text()

        if text:
            story_text += text + "\n\n"

    document.close()

    return {
        "title": None,
        "author": None,
        "language": None,
        "text": story_text.strip()
    }


# =====================================================
# TXT EXTRACTION
# =====================================================

def extract_txt(file_path):

    encodings = [
        "utf-8",
        "utf-8-sig",
        "latin-1"
    ]

    story_text = ""

    for encoding in encodings:

        try:

            with open(
                file_path,
                "r",
                encoding=encoding
            ) as file:

                story_text = file.read()

            break

        except UnicodeDecodeError:
            continue

    return {
        "title": None,
        "author": None,
        "language": None,
        "text": story_text.strip()
    }


# =====================================================
# UNIVERSAL FILE PROCESSOR
# =====================================================

def extract_story(file_path):

    extension = os.path.splitext(
        file_path
    )[1].lower()

    if extension == ".epub":

        return extract_epub(file_path)

    elif extension == ".pdf":

        return extract_pdf(file_path)

    elif extension == ".txt":

        return extract_txt(file_path)

    else:

        raise ValueError(
            f"Unsupported file type: {extension}"
        )


# =====================================================
# TEST / DIRECT EXECUTION
# =====================================================

if __name__ == "__main__":

    print("=" * 60)
    print("STORY EXTRACTION TOOL")
    print("=" * 60)

    for category in sorted(
        os.listdir(dataset_folder)
    ):

        category_path = os.path.join(
            dataset_folder,
            category
        )

        if not os.path.isdir(category_path):
            continue

        print(
            f"\nScanning Category : {category}"
        )

        for filename in sorted(
            os.listdir(category_path)
        ):

            extension = os.path.splitext(
                filename
            )[1].lower()

            if extension not in (
                ".epub",
                ".pdf",
                ".txt"
            ):
                continue

            file_path = os.path.join(
                category_path,
                filename
            )

            print(
                f"Processing : {filename}"
            )

            try:

                result = extract_story(
                    file_path
                )

                text = result["text"]

                if not text:

                    print(
                        "⚠ No text extracted"
                    )

                    continue

                print(
                    f"Words : {len(text.split())}"
                )

                print(
                    "✅ Extraction successful"
                )

            except Exception as e:

                print(
                    f"❌ Failed: {e}"
                )

    print("\n")
    print("=" * 60)
    print("EXTRACTION TEST COMPLETED")
    print("=" * 60)