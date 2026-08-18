from database import get_engine
from sqlalchemy import text


# ============================================================
# DATABASE CONNECTION
# ============================================================

engine = get_engine()


print("====================================")
print("INTERACTION DATA CHECK")
print("====================================")


# ============================================================
# READING HISTORY
# ============================================================

print()
print("------------------------------------")
print("READING HISTORY")
print("------------------------------------")


with engine.connect() as connection:

    rows = connection.execute(
        text("""
            SELECT
                history_id,
                user_id,
                story_id,
                read_at
            FROM reading_history
            ORDER BY history_id DESC
            LIMIT 20
        """)
    ).fetchall()


    if rows:

        for row in rows:

            print(
                f"history_id={row.history_id}, "
                f"user_id={row.user_id}, "
                f"story_id={row.story_id}, "
                f"read_at={row.read_at}"
            )

    else:

        print("No reading history found.")


# ============================================================
# LIKES
# ============================================================

print()
print("------------------------------------")
print("LIKES")
print("------------------------------------")


with engine.connect() as connection:

    rows = connection.execute(
        text("""
            SELECT
                like_id,
                story_id,
                user_id,
                created_at
            FROM likes
            ORDER BY like_id DESC
            LIMIT 20
        """)
    ).fetchall()


    if rows:

        for row in rows:

            print(
                f"like_id={row.like_id}, "
                f"user_id={row.user_id}, "
                f"story_id={row.story_id}, "
                f"created_at={row.created_at}"
            )

    else:

        print("No likes found.")


# ============================================================
# RATINGS
# ============================================================

print()
print("------------------------------------")
print("RATINGS")
print("------------------------------------")


with engine.connect() as connection:

    rows = connection.execute(
        text("""
            SELECT
                rating_id,
                story_id,
                user_id,
                rating,
                created_at
            FROM ratings
            ORDER BY rating_id DESC
            LIMIT 20
        """)
    ).fetchall()


    if rows:

        for row in rows:

            print(
                f"rating_id={row.rating_id}, "
                f"user_id={row.user_id}, "
                f"story_id={row.story_id}, "
                f"rating={row.rating}, "
                f"created_at={row.created_at}"
            )

    else:

        print("No ratings found.")


# ============================================================
# SUMMARY
# ============================================================

print()
print("====================================")
print("INTERACTION CHECK COMPLETE")
print("====================================")