from database import get_engine


engine = get_engine()

try:

    with engine.connect() as connection:

        print("====================================")
        print("MYSQL CONNECTION SUCCESSFUL")
        print("====================================")

except Exception as e:

    print("MYSQL CONNECTION FAILED")
    print(e)