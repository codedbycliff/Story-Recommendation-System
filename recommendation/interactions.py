from sqlalchemy import text


class InteractionManager:

    def __init__(self, engine):

        self.engine = engine


    # ========================================================
    # RESOLVE USER
    # ========================================================

    def resolve_user(self, user_identifier):

        query = text("""
            SELECT
                user_id,
                username
            FROM users
            WHERE username = :identifier
               OR CAST(user_id AS CHAR) = :identifier
            LIMIT 1
        """)

        with self.engine.connect() as connection:

            result = connection.execute(
                query,
                {
                    "identifier": str(
                        user_identifier
                    )
                }
            ).fetchone()


        if result is None:

            return None


        return {
            "user_id": int(result.user_id),
            "username": result.username
        }


    # ========================================================
    # RECORD READ
    # ========================================================

    def record_read(
        self,
        user_identifier,
        story_id
    ):

        user = self.resolve_user(
            user_identifier
        )


        if user is None:

            raise ValueError(
                "User not found."
            )


        with self.engine.begin() as connection:

            # ----------------------------------------------
            # Record reading history
            # ----------------------------------------------

            connection.execute(
                text("""
                    INSERT INTO reading_history
                    (
                        user_id,
                        story_id,
                        read_at
                    )
                    VALUES
                    (
                        :user_id,
                        :story_id,
                        NOW()
                    )
                """),
                {
                    "user_id": user["username"],
                    "story_id": int(story_id)
                }
            )


            # ----------------------------------------------
            # Increment story read count
            # ----------------------------------------------

            connection.execute(
                text("""
                    UPDATE stories
                    SET read_count =
                        COALESCE(read_count, 0) + 1
                    WHERE story_id = :story_id
                """),
                {
                    "story_id": int(story_id)
                }
            )


        return user


    # ========================================================
    # LIKE STORY
    # ========================================================

    def like_story(
        self,
        user_identifier,
        story_id
    ):

        user = self.resolve_user(
            user_identifier
        )


        if user is None:

            raise ValueError(
                "User not found."
            )


        # ----------------------------------------------------
        # Check whether already liked
        # ----------------------------------------------------

        check_query = text("""
            SELECT like_id
            FROM likes
            WHERE user_id = :user_id
              AND story_id = :story_id
            LIMIT 1
        """)


        with self.engine.connect() as connection:

            existing = connection.execute(
                check_query,
                {
                    "user_id": user["user_id"],
                    "story_id": int(story_id)
                }
            ).fetchone()


        if existing is not None:

            return {
                "status": "already_liked",
                "user_id": user["user_id"],
                "story_id": int(story_id)
            }


        # ----------------------------------------------------
        # Insert like
        # ----------------------------------------------------

        with self.engine.begin() as connection:

            connection.execute(
                text("""
                    INSERT INTO likes
                    (
                        story_id,
                        user_id,
                        created_at
                    )
                    VALUES
                    (
                        :story_id,
                        :user_id,
                        NOW()
                    )
                """),
                {
                    "story_id": int(story_id),
                    "user_id": user["user_id"]
                }
            )


            # ----------------------------------------------
            # Update story like count
            # ----------------------------------------------

            connection.execute(
                text("""
                    UPDATE stories
                    SET like_count =
                        COALESCE(like_count, 0) + 1
                    WHERE story_id = :story_id
                """),
                {
                    "story_id": int(story_id)
                }
            )


        return {
            "status": "liked",
            "user_id": user["user_id"],
            "story_id": int(story_id)
        }


    # ========================================================
    # RATE STORY
    # ========================================================

    def rate_story(
        self,
        user_identifier,
        story_id,
        rating
    ):

        user = self.resolve_user(
            user_identifier
        )


        if user is None:

            raise ValueError(
                "User not found."
            )


        rating = float(rating)


        # ----------------------------------------------------
        # Validate rating
        # ----------------------------------------------------

        if rating < 1.0 or rating > 5.0:

            raise ValueError(
                "Rating must be between 1.0 and 5.0."
            )


        # ----------------------------------------------------
        # Check existing rating
        # ----------------------------------------------------

        check_query = text("""
            SELECT
                rating_id,
                rating
            FROM ratings
            WHERE user_id = :user_id
              AND story_id = :story_id
            LIMIT 1
        """)


        with self.engine.connect() as connection:

            existing = connection.execute(
                check_query,
                {
                    "user_id": user["user_id"],
                    "story_id": int(story_id)
                }
            ).fetchone()


        # ----------------------------------------------------
        # UPDATE EXISTING RATING
        # ----------------------------------------------------

        if existing is not None:

            with self.engine.begin() as connection:

                connection.execute(
                    text("""
                        UPDATE ratings
                        SET rating = :rating
                        WHERE rating_id = :rating_id
                    """),
                    {
                        "rating": rating,
                        "rating_id": existing.rating_id
                    }
                )


            status = "rating_updated"


        # ----------------------------------------------------
        # CREATE NEW RATING
        # ----------------------------------------------------

        else:

            with self.engine.begin() as connection:

                connection.execute(
                    text("""
                        INSERT INTO ratings
                        (
                            story_id,
                            user_id,
                            rating,
                            created_at
                        )
                        VALUES
                        (
                            :story_id,
                            :user_id,
                            :rating,
                            NOW()
                        )
                    """),
                    {
                        "story_id": int(story_id),
                        "user_id": user["user_id"],
                        "rating": rating
                    }
                )


            status = "rating_created"


        # ----------------------------------------------------
        # RECALCULATE STORY RATING
        # ----------------------------------------------------

        with self.engine.begin() as connection:

            connection.execute(
                text("""
                    UPDATE stories
                    SET
                        average_rating = (
                            SELECT
                                COALESCE(
                                    AVG(rating),
                                    0
                                )
                            FROM ratings
                            WHERE story_id = :story_id
                        ),

                        rating_count = (
                            SELECT
                                COUNT(*)
                            FROM ratings
                            WHERE story_id = :story_id
                        )

                    WHERE story_id = :story_id
                """),
                {
                    "story_id": int(story_id)
                }
            )


        return {
            "status": status,
            "user_id": user["user_id"],
            "story_id": int(story_id),
            "rating": rating
        }