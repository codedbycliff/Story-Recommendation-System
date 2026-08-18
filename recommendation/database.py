from sqlalchemy import create_engine


DB_USER = "root"
DB_PASSWORD = "motunanu888"
DB_HOST = "localhost"
DB_PORT = 3306
DB_NAME = "story_recommendation_db"


DATABASE_URL = (
    f"mysql+pymysql://"
    f"{DB_USER}:{DB_PASSWORD}@"
    f"{DB_HOST}:{DB_PORT}/{DB_NAME}"
)


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


def get_engine():
    return engine