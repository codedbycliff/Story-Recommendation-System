from database import get_engine
from sqlalchemy import text


engine = get_engine()


print("====================================")
print("STORY FILE CHECK")
print("====================================")


with engine.connect() as connection:

    rows = connection.execute(
        text("""
            SELECT
                story_id,
                title,
                author,
                text_file
            FROM stories
            ORDER BY story_id
            LIMIT 10
        """)
    ).fetchall()


    for row in rows:

        print()
        print("------------------------------------")
        print("Story ID :", row.story_id)
        print("Title    :", row.title)
        print("Author   :", row.author)
        print("Text file:", row.text_file)


print()
print("====================================")