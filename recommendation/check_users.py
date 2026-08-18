from database import get_engine
import pandas as pd


engine = get_engine()


query = """
SELECT
    user_id,
    username,
    email
FROM users
ORDER BY user_id
"""


users_df = pd.read_sql(
    query,
    engine
)


print("====================================")
print("USERS")
print("====================================")

print(users_df.to_string(index=False))

print("====================================")