from database import get_engine
from sqlalchemy import text


# ============================================================
# DATABASE CONNECTION
# ============================================================

engine = get_engine()


print("====================================")
print("CREATING READING PROGRESS TABLE")
print("====================================")


# ============================================================
# CREATE TABLE
# ============================================================

with engine.begin() as connection:

    connection.execute(
        text("""
            CREATE TABLE IF NOT EXISTS reading_progress (

                progress_id INT AUTO_INCREMENT PRIMARY KEY,

                user_id VARCHAR(100) NOT NULL,

                story_id INT NOT NULL,

                progress_percent DECIMAL(5,2)
                    DEFAULT 0.00,

                completed BOOLEAN
                    DEFAULT FALSE,

                started_at TIMESTAMP
                    DEFAULT CURRENT_TIMESTAMP,

                last_read_at TIMESTAMP
                    DEFAULT CURRENT_TIMESTAMP
                    ON UPDATE CURRENT_TIMESTAMP,

                completed_at TIMESTAMP NULL,

                UNIQUE KEY
                    unique_user_story
                    (user_id, story_id)

            )
        """)
    )


print()
print("Reading progress table created successfully.")


# ============================================================
# VERIFY
# ============================================================

with engine.connect() as connection:

    result = connection.execute(
        text("""
            DESCRIBE reading_progress
        """)
    ).fetchall()


print()
print("------------------------------------")
print("READING_PROGRESS TABLE")
print("------------------------------------")


for row in result:

    print(
        row[0],
        "|",
        row[1]
    )


print()
print("====================================")
print("STEP 77A COMPLETE")
print("====================================")