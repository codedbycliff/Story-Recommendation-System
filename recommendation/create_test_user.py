from database import get_engine
from sqlalchemy import text


engine = get_engine()


username = "user001"
email = "user001@example.com"
password_hash = "test_password"


with engine.begin() as connection:

    # Check whether user already exists
    existing = connection.execute(
        text("""
            SELECT user_id
            FROM users
            WHERE username = :username
            LIMIT 1
        """),
        {
            "username": username
        }
    ).fetchone()


    if existing:

        print("====================================")
        print("USER ALREADY EXISTS")
        print("====================================")
        print("user_id :", existing.user_id)
        print("username:", username)

    else:

        connection.execute(
            text("""
                INSERT INTO users
                (
                    username,
                    email,
                    password_hash,
                    created_at
                )
                VALUES
                (
                    :username,
                    :email,
                    :password_hash,
                    NOW()
                )
            """),
            {
                "username": username,
                "email": email,
                "password_hash": password_hash
            }
        )


        print("====================================")
        print("USER CREATED")
        print("====================================")
        print("username:", username)


print("====================================")