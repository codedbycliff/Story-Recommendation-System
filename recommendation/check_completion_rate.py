from database import get_engine
from sqlalchemy import text


# ============================================================
# DATABASE
# ============================================================

engine = get_engine()


print("====================================")
print("COMPLETION RATE CHECK")
print("====================================")


# ============================================================
# GET USER READING PROGRESS
# ============================================================

query = text("""
    SELECT
        rp.user_id,
        rp.story_id,
        s.title,
        rp.progress_percent,
        rp.completed
    FROM reading_progress rp
    LEFT JOIN stories s
        ON rp.story_id = s.story_id
    ORDER BY
        rp.user_id,
        rp.story_id
""")


with engine.connect() as connection:

    rows = connection.execute(
        query
    ).mappings().all()


# ============================================================
# DISPLAY
# ============================================================

if not rows:

    print()
    print("No reading progress found.")

else:

    for row in rows:

        print()
        print("------------------------------------")

        print(
            "User:",
            row["user_id"]
        )

        print(
            "Story ID:",
            row["story_id"]
        )

        print(
            "Title:",
            row["title"]
        )

        print(
            "Progress:",
            float(
                row["progress_percent"]
            ),
            "%"
        )

        print(
            "Completed:",
            bool(
                row["completed"]
            )
        )


# ============================================================
# USER-LEVEL COMPLETION RATE
# ============================================================

print()
print("====================================")
print("USER COMPLETION RATES")
print("====================================")


completion_query = text("""
    SELECT
        user_id,

        COUNT(*) AS stories_started,

        SUM(
            CASE
                WHEN completed = TRUE
                THEN 1
                ELSE 0
            END
        ) AS stories_completed,

        ROUND(
            AVG(progress_percent),
            2
        ) AS average_progress,

        ROUND(
            (
                SUM(
                    CASE
                        WHEN completed = TRUE
                        THEN 1
                        ELSE 0
                    END
                )
                /
                COUNT(*)
            ) * 100,
            2
        ) AS completion_rate

    FROM reading_progress

    GROUP BY user_id
""")


with engine.connect() as connection:

    results = connection.execute(
        completion_query
    ).mappings().all()


if not results:

    print("No users with reading progress.")

else:

    for row in results:

        print()
        print("------------------------------------")

        print(
            "User:",
            row["user_id"]
        )

        print(
            "Stories started:",
            row["stories_started"]
        )

        print(
            "Stories completed:",
            row["stories_completed"]
        )

        print(
            "Average progress:",
            float(
                row["average_progress"]
            ),
            "%"
        )

        print(
            "Completion rate:",
            float(
                row["completion_rate"]
            ),
            "%"
        )


print()
print("====================================")
print("COMPLETION RATE CHECK COMPLETE")
print("====================================")