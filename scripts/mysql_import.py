import mysql.connector
import pandas as pd
import os


# =====================================================
# PROJECT PATH
# =====================================================

project_root = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

csv_path = os.path.join(
    project_root,
    "dataset.csv"
)


# =====================================================
# CHECK CSV
# =====================================================

if not os.path.exists(csv_path):

    print("❌ dataset.csv not found!")

    print(f"Expected location:")
    print(csv_path)

    exit()


# =====================================================
# READ CSV
# =====================================================

df = pd.read_csv(
    csv_path
)

print(
    f"Dataset loaded successfully."
)

print(
    f"Stories found in CSV: {len(df)}"
)


# =====================================================
# DATABASE CONNECTION
# =====================================================

try:

    connection = mysql.connector.connect(

        host="localhost",

        user="root",

        password="motunanu888",

        database="story_recommendation_db"

    )

    cursor = connection.cursor()

    print(
        "Connected Successfully!"
    )


except mysql.connector.Error as e:

    print(
        "❌ MySQL connection failed!"
    )

    print(
        f"Reason: {e}"
    )

    exit()


# =====================================================
# VARIABLES
# =====================================================

stories_imported = 0
stories_skipped = 0
categories_added = 0


# =====================================================
# PROCESS EVERY STORY
# =====================================================

for index, row in df.iterrows():

    print("\n" + "=" * 60)

    print(
        f"Processing Story "
        f"{index + 1}/{len(df)}"
    )


    # =================================================
    # READ CSV VALUES
    # =================================================

    title = str(
        row["title"]
    ).strip()

    author = str(
        row["author"]
    ).strip()

    category = str(
        row["category"]
    ).strip().lower()

    language = str(
        row["language"]
    ).strip()

    word_count = int(
        row["word_count"]
    )

    filename = str(
        row["filename"]
    ).strip()

    text_file = str(
        row["text_file"]
    ).strip()

    summary = str(
        row.get("summary", "")
    ).strip()


    # =================================================
    # RATING VALUES
    # =================================================

    average_rating = 0.00

    rating_count = 0


    # =================================================
    # DISPLAY
    # =================================================

    print(
        f"Title    : {title}"
    )

    print(
        f"Author   : {author}"
    )

    print(
        f"Category : {category}"
    )

    print(
        f"Words    : {word_count}"
    )


    # =================================================
    # FIND CATEGORY
    # =================================================

    cursor.execute(
        """
        SELECT category_id
        FROM categories
        WHERE category_name = %s
        """,
        (category,)
    )

    category_result = cursor.fetchone()


    # =================================================
    # CREATE CATEGORY IF NEEDED
    # =================================================

    if category_result is None:

        cursor.execute(
            """
            INSERT INTO categories
            (
                category_name
            )
            VALUES
            (
                %s
            )
            """,
            (category,)
        )

        connection.commit()

        category_id = cursor.lastrowid

        categories_added += 1

        print(
            f"✅ New category added: {category}"
        )


    else:

        category_id = category_result[0]

        print(
            f"Category ID : {category_id}"
        )


    # =================================================
    # CHECK DUPLICATE STORY
    # =================================================

    cursor.execute(
        """
        SELECT story_id
        FROM stories
        WHERE filename = %s
        """,
        (filename,)
    )

    existing_story = cursor.fetchone()


    if existing_story:

        print(
            "⚠ Story already exists."
        )

        print(
            f"Existing Story ID: "
            f"{existing_story[0]}"
        )

        print(
            "Skipping..."
        )

        stories_skipped += 1

        continue


    # =================================================
    # INSERT STORY
    # =================================================

    cursor.execute(
        """
        INSERT INTO stories
        (
            title,
            author,
            category_id,
            language,
            word_count,
            filename,
            text_file,
            summary,
            average_rating,
            rating_count
        )

        VALUES
        (
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s
        )
        """,

        (
            title,
            author,
            category_id,
            language,
            word_count,
            filename,
            text_file,
            summary,
            average_rating,
            rating_count
        )
    )


    connection.commit()


    # =================================================
    # SUCCESS
    # =================================================

    story_id = cursor.lastrowid

    stories_imported += 1

    print(
        f"✅ Story imported successfully!"
    )

    print(
        f"Story ID : {story_id}"
    )


# =====================================================
# CLOSE DATABASE
# =====================================================

cursor.close()

connection.close()


# =====================================================
# FINAL REPORT
# =====================================================

print("\n")

print(
    "=" * 60
)

print(
    "MYSQL IMPORT COMPLETED"
)

print(
    "=" * 60
)

print(
    f"Stories Imported : {stories_imported}"
)

print(
    f"Stories Skipped  : {stories_skipped}"
)

print(
    f"Categories Added : {categories_added}"
)

print(
    "=" * 60
)

