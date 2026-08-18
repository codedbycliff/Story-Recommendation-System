from database import get_engine
from sqlalchemy import inspect


engine = get_engine()

inspector = inspect(engine)


tables = [
    "users",
    "stories",
    "reading_history",
    "ratings",
    "likes"
]


print("====================================")
print("DATABASE SCHEMA")
print("====================================")


for table in tables:

    print()
    print("------------------------------------")
    print("TABLE:", table)
    print("------------------------------------")

    if table not in inspector.get_table_names():

        print("TABLE DOES NOT EXIST")
        continue

    columns = inspector.get_columns(table)

    for column in columns:

        print(
            column["name"],
            "|",
            column["type"]
        )


print()
print("====================================")