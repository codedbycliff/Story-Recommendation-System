from database import get_engine
from sqlalchemy import text
import pandas as pd


# ============================================================
# DATABASE
# ============================================================

engine = get_engine()


print("====================================")
print("COMPLETION FEATURES")
print("====================================")


# ============================================================
# QUERY
# ============================================================

query = text("""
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
            4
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
            ),
            4
        ) AS completion_rate

    FROM reading_progress

    GROUP BY user_id
""")


# ============================================================
# LOAD DATA
# ============================================================

with engine.connect() as connection:

    completion_df = pd.read_sql(
        query,
        connection
    )


# ============================================================
# DISPLAY
# ============================================================

print()

print(
    "Rows:",
    len(completion_df)
)

print()

print(
    completion_df
)


print()
print("====================================")
print("COMPLETION FEATURE COLUMNS")
print("====================================")

print(
    completion_df.columns.tolist()
)