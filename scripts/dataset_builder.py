from ebooklib import epub, ITEM_DOCUMENT
from bs4 import BeautifulSoup
import pandas as pd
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

os.makedirs(
    extracted_folder,
    exist_ok=True
)


# =====================================================
# VARIABLES
# =====================================================

stories = []

processed = 0
skipped = 0
warnings = 0

SUPPORTED_EXTENSIONS = (
    ".epub",
    ".pdf",
    ".txt"
)


# =====================================================
# HELPER FUNCTION
# =====================================================

def get_filename_title(filename):

    return (
        os.path.splitext(filename)[0]
        .replace("-", " ")
        .replace("_", " ")
        .strip()
        .title()
    )


# =====================================================
# EPUB PROCESSOR
# =====================================================

def process_epub(file_path):

    book = epub.read_epub(file_path)

    title = None
    author = None
    language = None

    # -----------------------------
    # Title
    # -----------------------------

    try:

        metadata = book.get_metadata(
            "DC",
            "title"
        )

        if metadata and metadata[0][0]:

            title = metadata[0][0].strip()

    except Exception:
        pass

    # -----------------------------
    # Author
    # -----------------------------

    try:

        metadata = book.get_metadata(
            "DC",
            "creator"
        )

        if metadata and metadata[0][0]:

            author = metadata[0][0].strip()

    except Exception:
        pass

    # -----------------------------
    # Language
    # -----------------------------

    try:

        metadata = book.get_metadata(
            "DC",
            "language"
        )

        if metadata and metadata[0][0]:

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

                story_text += text
                story_text += "\n\n"

    return {
        "title": title,
        "author": author,
        "language": language,
        "text": story_text.strip()
    }


# =====================================================
# PDF PROCESSOR
# =====================================================

def process_pdf(file_path):

    document = fitz.open(file_path)

    title = None
    author = None
    language = None

    # ---------------------------------------------
    # Try PDF built-in metadata
    # ---------------------------------------------

    metadata = document.metadata

    if metadata:

        title = metadata.get("title")
        author = metadata.get("author")
        language = metadata.get("language")

        # Ignore empty metadata
        if title:
            title = title.strip()

        if author:
            author = author.strip()

        if language:
            language = language.strip()

    # ---------------------------------------------
    # Extract PDF text
    # ---------------------------------------------

    story_text = ""

    for page in document:

        text = page.get_text()

        if text:

            story_text += text
            story_text += "\n\n"

    document.close()

    return {
        "title": title,
        "author": author,
        "language": language,
        "text": story_text.strip()
    }


# =====================================================
# TXT PROCESSOR
# =====================================================

def process_txt(file_path):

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

def process_file(file_path):

    extension = os.path.splitext(
        file_path
    )[1].lower()

    if extension == ".epub":

        return process_epub(file_path)

    elif extension == ".pdf":

        return process_pdf(file_path)

    elif extension == ".txt":

        return process_txt(file_path)

    else:

        raise ValueError(
            f"Unsupported file type: {extension}"
        )


# =====================================================
# SCAN DATASET
# =====================================================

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

    for file in sorted(
        os.listdir(category_path)
    ):

        extension = os.path.splitext(
            file
        )[1].lower()

        # Ignore unsupported files
        if extension not in SUPPORTED_EXTENSIONS:

            continue

        print(
            f"\nProcessing : {file}"
        )

        file_path = os.path.join(
            category_path,
            file
        )

        # =================================================
        # EXTRACT
        # =================================================

        try:

            result = process_file(
                file_path
            )

        except Exception as e:

            print(
                "❌ Could not process file"
            )

            print(
                f"Reason : {e}"
            )

            skipped += 1

            continue

        # =================================================
        # METADATA
        # =================================================

        title = result["title"]
        author = result["author"]
        language = result["language"]

        # ---------------------------------------------
        # Missing title
        # ---------------------------------------------

        if not title:

            title = get_filename_title(
                file
            )

            warnings += 1

            print(
                "⚠ Title missing. "
                "Using filename."
            )

        # ---------------------------------------------
        # Missing author
        # ---------------------------------------------

        if not author:

            author = "Unknown"

            warnings += 1

            print(
                "⚠ Author missing. "
                "Using 'Unknown'."
            )

        # ---------------------------------------------
        # Missing language
        # ---------------------------------------------

        if not language:

            language = "en"

            warnings += 1

            print(
                "⚠ Language missing. "
                "Using 'en'."
            )

        # =================================================
        # STORY TEXT
        # =================================================

        story_text = result["text"]

        if not story_text:

            print(
                "⚠ Empty story. Skipped."
            )

            skipped += 1

            continue

        # =================================================
        # WORD COUNT
        # =================================================

        word_count = len(
            story_text.split()
        )

        # =================================================
        # SAVE TXT
        # =================================================

        txt_filename = (
            os.path.splitext(file)[0]
            + ".txt"
        )

        txt_path = os.path.join(
            extracted_folder,
            txt_filename
        )

        with open(
            txt_path,
            "w",
            encoding="utf-8"
        ) as txt_file:

            txt_file.write(
                story_text
            )

        # =================================================
        # CREATE DATASET RECORD
        # =================================================

        story = {

            "title": title,

            "author": author,

            "category": category.lower(),

            "language": language,

            "word_count": word_count,

            # -----------------------------------------
            # Recommendation fields
            # -----------------------------------------

            "average_rating": 0.0,

            "rating_count": 0,

            "filename": file,

            "text_file": txt_filename,

            "summary": ""

        }

        stories.append(story)

        processed += 1

        # =================================================
        # DISPLAY
        # =================================================

        print(
            f"Processed Story : {processed}"
        )

        print(
            f"Title      : {title}"
        )

        print(
            f"Author     : {author}"
        )

        print(
            f"Category   : {category.lower()}"
        )

        print(
            f"Language   : {language}"
        )

        print(
            f"File Type  : {extension}"
        )

        print(
            f"Words      : {word_count}"
        )

        print(
            f"Rating     : {0.0}"
        )

        print(
            "-" * 60
        )


# =====================================================
# CREATE DATAFRAME
# =====================================================

df = pd.DataFrame(
    stories
)


# =====================================================
# SAVE DATASET.CSV
# =====================================================

csv_path = os.path.join(
    project_root,
    "dataset.csv"
)

df.to_csv(
    csv_path,
    index=False,
    encoding="utf-8"
)


# =====================================================
# FINAL REPORT
# =====================================================

print("\n")

print(
    "=" * 60
)

print(
    "DATASET CREATED SUCCESSFULLY"
)

print(
    "=" * 60
)

print(
    f"Stories Imported : {processed}"
)

print(
    f"Stories Skipped  : {skipped}"
)

print(
    f"Warnings         : {warnings}"
)

print(
    "\nCSV Location :"
)

print(
    csv_path
)

print(
    "\nTXT Files Location :"
)

print(
    extracted_folder
)

print(
    "=" * 60
)