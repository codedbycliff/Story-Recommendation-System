import mysql.connector

try:

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="motunanu888",
        database="story_recommendation_db"
    )

    if connection.is_connected():
        print("✅ MySQL connection successful!")

    connection.close()

except Exception as e:

    print("❌ MySQL connection failed!")
    print(e)