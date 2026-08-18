from flask import Flask, jsonify, request
from flask_cors import CORS

from .recommender import StoryRecommender
from .interactions import InteractionManager


# ============================================================
# CREATE FLASK APPLICATION
# ============================================================

app = Flask(__name__)

CORS(app)


# ============================================================
# INITIALIZE RECOMMENDATION ENGINE
# ============================================================

print("====================================")
print("STARTING RECOMMENDATION API")
print("====================================")

recommender = StoryRecommender()

interaction_manager = InteractionManager(
    recommender.engine
)

print("====================================")
print("API READY")
print("====================================")


# ============================================================
# HOME ROUTE
# ============================================================

@app.route(
    "/",
    methods=["GET"]
)
def home():

    return jsonify({
        "message": "Story Recommendation API",
        "status": "running"
    })


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route(
    "/health",
    methods=["GET"]
)
def health():

    return jsonify({
        "status": "healthy"
    })


# ============================================================
# RECOMMENDATIONS
# ============================================================

@app.route(
    "/api/recommendations/<user_id>",
    methods=["GET"]
)
def get_recommendations(user_id):

    # --------------------------------------------------------
    # GET LIMIT
    # --------------------------------------------------------

    try:

        limit = int(
            request.args.get(
                "limit",
                10
            )
        )

    except ValueError:

        return jsonify({
            "error": "limit must be an integer"
        }), 400


    # --------------------------------------------------------
    # VALIDATE LIMIT
    # --------------------------------------------------------

    if limit < 1:

        return jsonify({
            "error": "limit must be at least 1"
        }), 400


    if limit > 50:

        limit = 50


    # --------------------------------------------------------
    # GENERATE RECOMMENDATIONS
    # --------------------------------------------------------

    try:

        recommendations = (
            recommender.recommend(
                user_id=user_id,
                top_n=limit
            )
        )


        # ----------------------------------------------------
        # NO RECOMMENDATIONS
        # ----------------------------------------------------

        if recommendations.empty:

            return jsonify({

                "user_id": user_id,

                "count": 0,

                "recommendations": []

            })


        # ----------------------------------------------------
        # CONVERT DATAFRAME TO JSON
        # ----------------------------------------------------

        result = []


        for _, row in recommendations.iterrows():

            result.append({

                "story_id": int(
                    row["story_id"]
                ),

                "title": str(
                    row["title"]
                ),

                "author": str(
                    row["author"]
                ),

                "category": str(
                    row["category_name"]
                ),

                "sbert_similarity": float(
                    row["sbert_similarity"]
                ),

                "ranking_score": float(
                    row["ranking_score"]
                )

            })


        return jsonify({

            "user_id": user_id,

            "count": len(result),

            "recommendations": result

        })


    except Exception as e:

        print(
            "Recommendation error:",
            str(e)
        )


        return jsonify({

            "error":
                "Unable to generate recommendations",

            "details":
                str(e)

        }), 500

# ============================================================
# GET STORY
# ============================================================

@app.route(
    "/api/stories/<int:story_id>",
    methods=["GET"]
)
def get_story(story_id):

    import os

    from pathlib import Path

    from sqlalchemy import text


    # --------------------------------------------------------
    # GET STORY INFORMATION FROM DATABASE
    # --------------------------------------------------------

    try:

        with recommender.engine.connect() as connection:

            story = connection.execute(
                text("""
                    SELECT
                        s.story_id,
                        s.title,
                        s.author,
                        s.text_file,
                        c.category_name
                    FROM stories s
                    LEFT JOIN categories c
                        ON s.category_id = c.category_id
                    WHERE s.story_id = :story_id
                    LIMIT 1
                """),
                {
                    "story_id": story_id
                }
            ).mappings().first()


        # ----------------------------------------------------
        # STORY NOT FOUND
        # ----------------------------------------------------

        if not story:

            return jsonify({

                "success": False,

                "error":
                    "Story not found."

            }), 404


        # ----------------------------------------------------
        # STORY FILE
        # ----------------------------------------------------

        filename = story["text_file"]


        if not filename:

            return jsonify({

                "success": False,

                "error":
                    "Story content file is not available."

            }), 404


        # ----------------------------------------------------
        # PROJECT ROOT
        # ----------------------------------------------------

        project_root = (
            Path(__file__)
            .resolve()
            .parent
            .parent
        )


        extracted_dir = (
            project_root /
            "extracted"
        )


        # ----------------------------------------------------
        # SECURITY CHECK
        # ----------------------------------------------------

        safe_filename = (
            Path(filename)
            .name
        )


        story_path = (
            extracted_dir /
            safe_filename
        )


        # ----------------------------------------------------
        # CHECK FILE
        # ----------------------------------------------------

        if not story_path.exists():

            return jsonify({

                "success": False,

                "error":
                    "Story content file not found.",

                "filename":
                    safe_filename

            }), 404


        if not story_path.is_file():

            return jsonify({

                "success": False,

                "error":
                    "Story content path is not a file."

            }), 404


        # ----------------------------------------------------
        # READ STORY
        # ----------------------------------------------------

        content = story_path.read_text(
            encoding="utf-8",
            errors="replace"
        )


        # ----------------------------------------------------
        # RETURN STORY
        # ----------------------------------------------------

        return jsonify({

            "success": True,

            "story": {

                "story_id":
                    int(story["story_id"]),

                "title":
                    str(story["title"]),

                "author":
                    str(story["author"]),

                "category":
                    str(
                        story["category_name"]
                        or "Unknown"
                    ),

                "content":
                    content

            }

        })


    except Exception as e:

        print(
            "Story loading error:",
            str(e)
        )


        return jsonify({

            "success": False,

            "error":
                "Unable to load story.",

            "details":
                str(e)

        }), 500
# ============================================================
# RECORD STORY READ
# ============================================================

@app.route(
    "/api/interactions/read",
    methods=["POST"]
)
def record_read():

    data = request.get_json()


    # --------------------------------------------------------
    # CHECK REQUEST BODY
    # --------------------------------------------------------

    if not data:

        return jsonify({

            "success": False,

            "error":
                "Request body is required."

        }), 400


    user_id = data.get(
        "user_id"
    )

    story_id = data.get(
        "story_id"
    )


    # --------------------------------------------------------
    # VALIDATE DATA
    # --------------------------------------------------------

    if (
        not user_id
        or story_id is None
    ):

        return jsonify({

            "success": False,

            "error":
                "user_id and story_id are required."

        }), 400


    # --------------------------------------------------------
    # RECORD READ
    # --------------------------------------------------------

    try:

        result = (
            interaction_manager.record_read(
                user_id,
                story_id
            )
        )


        return jsonify({

            "success": True,

            "message":
                "Story read recorded.",

            **result

        })


    except Exception as e:

        print(
            "Read interaction error:",
            str(e)
        )


        return jsonify({

            "success": False,

            "error": str(e)

        }), 400


# ============================================================
# LIKE STORY
# ============================================================

@app.route(
    "/api/interactions/like",
    methods=["POST"]
)
def like_story():

    data = request.get_json()


    # --------------------------------------------------------
    # CHECK REQUEST BODY
    # --------------------------------------------------------

    if not data:

        return jsonify({

            "success": False,

            "error":
                "Request body is required."

        }), 400


    user_id = data.get(
        "user_id"
    )

    story_id = data.get(
        "story_id"
    )


    # --------------------------------------------------------
    # VALIDATE DATA
    # --------------------------------------------------------

    if (
        not user_id
        or story_id is None
    ):

        return jsonify({

            "success": False,

            "error":
                "user_id and story_id are required."

        }), 400


    # --------------------------------------------------------
    # LIKE STORY
    # --------------------------------------------------------

    try:

        result = (
            interaction_manager.like_story(
                user_id,
                story_id
            )
        )


        return jsonify({

            "success": True,

            **result

        })


    except Exception as e:

        print(
            "Like interaction error:",
            str(e)
        )


        return jsonify({

            "success": False,

            "error": str(e)

        }), 400


# ============================================================
# RATE STORY
# ============================================================

@app.route(
    "/api/interactions/rating",
    methods=["POST"]
)
def rate_story():

    data = request.get_json()


    # --------------------------------------------------------
    # CHECK REQUEST BODY
    # --------------------------------------------------------

    if not data:

        return jsonify({

            "success": False,

            "error":
                "Request body is required."

        }), 400


    user_id = data.get(
        "user_id"
    )

    story_id = data.get(
        "story_id"
    )

    rating = data.get(
        "rating"
    )


    # --------------------------------------------------------
    # VALIDATE DATA
    # --------------------------------------------------------

    if (
        not user_id
        or story_id is None
        or rating is None
    ):

        return jsonify({

            "success": False,

            "error":
                (
                    "user_id, story_id and "
                    "rating are required."
                )

        }), 400


    # --------------------------------------------------------
    # RATE STORY
    # --------------------------------------------------------

    try:

        result = (
            interaction_manager.rate_story(
                user_id,
                story_id,
                rating
            )
        )


        return jsonify({

            "success": True,

            **result

        })


    except Exception as e:

        print(
            "Rating interaction error:",
            str(e)
        )


        return jsonify({

            "success": False,

            "error": str(e)

        }), 400


# ============================================================
# RUN SERVER
# ============================================================

# ============================================================
# START READING PROGRESS
# ============================================================

@app.route(
    "/api/progress/start",
    methods=["POST"]
)
def start_reading_progress():

    from sqlalchemy import text

    data = request.get_json()

    if not data:

        return jsonify({
            "success": False,
            "error": "Request body is required."
        }), 400


    user_id = data.get("user_id")
    story_id = data.get("story_id")


    if not user_id or story_id is None:

        return jsonify({
            "success": False,
            "error": "user_id and story_id are required."
        }), 400


    try:

        with recommender.engine.begin() as connection:

            # ------------------------------------------------
            # CHECK EXISTING PROGRESS
            # ------------------------------------------------

            existing = connection.execute(
                text("""
                    SELECT
                        progress_id,
                        progress_percent,
                        completed
                    FROM reading_progress
                    WHERE user_id = :user_id
                    AND story_id = :story_id
                    LIMIT 1
                """),
                {
                    "user_id": user_id,
                    "story_id": story_id
                }
            ).mappings().first()


            # ------------------------------------------------
            # CREATE NEW PROGRESS RECORD
            # ------------------------------------------------

            if not existing:

                connection.execute(
                    text("""
                        INSERT INTO reading_progress
                        (
                            user_id,
                            story_id,
                            progress_percent,
                            completed
                        )
                        VALUES
                        (
                            :user_id,
                            :story_id,
                            0.00,
                            FALSE
                        )
                    """),
                    {
                        "user_id": user_id,
                        "story_id": story_id
                    }
                )


                progress = connection.execute(
                    text("""
                        SELECT
                            progress_id,
                            progress_percent,
                            completed
                        FROM reading_progress
                        WHERE user_id = :user_id
                        AND story_id = :story_id
                        LIMIT 1
                    """),
                    {
                        "user_id": user_id,
                        "story_id": story_id
                    }
                ).mappings().first()


                return jsonify({

                    "success": True,

                    "status": "started",

                    "progress": {

                        "progress_id":
                            int(
                                progress["progress_id"]
                            ),

                        "progress_percent":
                            float(
                                progress[
                                    "progress_percent"
                                ]
                            ),

                        "completed":
                            bool(
                                progress["completed"]
                            )
                    }

                })


            # ------------------------------------------------
            # EXISTING PROGRESS
            # ------------------------------------------------

            return jsonify({

                "success": True,

                "status": "already_started",

                "progress": {

                    "progress_id":
                        int(
                            existing["progress_id"]
                        ),

                    "progress_percent":
                        float(
                            existing[
                                "progress_percent"
                            ]
                        ),

                    "completed":
                        bool(
                            existing["completed"]
                        )
                }

            })


    except Exception as e:

        print(
            "Start progress error:",
            str(e)
        )


        return jsonify({

            "success": False,

            "error":
                str(e)

        }), 500


# ============================================================
# UPDATE READING PROGRESS
# ============================================================

@app.route(
    "/api/progress/update",
    methods=["POST"]
)
def update_reading_progress():

    from sqlalchemy import text

    data = request.get_json()

    if not data:

        return jsonify({
            "success": False,
            "error": "Request body is required."
        }), 400


    user_id = data.get("user_id")
    story_id = data.get("story_id")

    progress_percent = data.get(
        "progress_percent"
    )


    if (
        not user_id
        or story_id is None
        or progress_percent is None
    ):

        return jsonify({

            "success": False,

            "error":
                "user_id, story_id and "
                "progress_percent are required."

        }), 400


    # --------------------------------------------------------
    # CONVERT PROGRESS
    # --------------------------------------------------------

    try:

        progress_percent = float(
            progress_percent
        )

    except (
        TypeError,
        ValueError
    ):

        return jsonify({

            "success": False,

            "error":
                "progress_percent must be a number."

        }), 400


    # --------------------------------------------------------
    # LIMIT PROGRESS
    # --------------------------------------------------------

    progress_percent = max(
        0.0,
        min(
            100.0,
            progress_percent
        )
    )


    try:

        with recommender.engine.begin() as connection:

            # ------------------------------------------------
            # CHECK EXISTING RECORD
            # ------------------------------------------------

            existing = connection.execute(
                text("""
                    SELECT
                        progress_id
                    FROM reading_progress
                    WHERE user_id = :user_id
                    AND story_id = :story_id
                    LIMIT 1
                """),
                {
                    "user_id": user_id,
                    "story_id": story_id
                }
            ).mappings().first()


            # ------------------------------------------------
            # CREATE IF MISSING
            # ------------------------------------------------

            if not existing:

                connection.execute(
                    text("""
                        INSERT INTO reading_progress
                        (
                            user_id,
                            story_id,
                            progress_percent,
                            completed
                        )
                        VALUES
                        (
                            :user_id,
                            :story_id,
                            :progress_percent,
                            FALSE
                        )
                    """),
                    {
                        "user_id": user_id,
                        "story_id": story_id,
                        "progress_percent":
                            progress_percent
                    }
                )


            # ------------------------------------------------
            # UPDATE EXISTING RECORD
            # ------------------------------------------------

            else:

                connection.execute(
                    text("""
                        UPDATE reading_progress
                        SET
                            progress_percent =
                                GREATEST(
                                    progress_percent,
                                    :progress_percent
                                )
                        WHERE user_id = :user_id
                        AND story_id = :story_id
                    """),
                    {
                        "user_id": user_id,
                        "story_id": story_id,
                        "progress_percent":
                            progress_percent
                    }
                )


            # ------------------------------------------------
            # GET CURRENT PROGRESS
            # ------------------------------------------------

            current = connection.execute(
                text("""
                    SELECT
                        progress_id,
                        progress_percent,
                        completed
                    FROM reading_progress
                    WHERE user_id = :user_id
                    AND story_id = :story_id
                    LIMIT 1
                """),
                {
                    "user_id": user_id,
                    "story_id": story_id
                }
            ).mappings().first()


        return jsonify({

            "success": True,

            "status":
                "progress_updated",

            "progress": {

                "progress_id":
                    int(
                        current["progress_id"]
                    ),

                "progress_percent":
                    float(
                        current[
                            "progress_percent"
                        ]
                    ),

                "completed":
                    bool(
                        current["completed"]
                    )
            }

        })


    except Exception as e:

        print(
            "Update progress error:",
            str(e)
        )


        return jsonify({

            "success": False,

            "error":
                str(e)

        }), 500


# ============================================================
# COMPLETE STORY
# ============================================================

@app.route(
    "/api/progress/complete",
    methods=["POST"]
)
def complete_story():

    from sqlalchemy import text

    data = request.get_json()

    if not data:

        return jsonify({

            "success": False,

            "error":
                "Request body is required."

        }), 400


    user_id = data.get("user_id")
    story_id = data.get("story_id")


    if not user_id or story_id is None:

        return jsonify({

            "success": False,

            "error":
                "user_id and story_id are required."

        }), 400


    try:

        with recommender.engine.begin() as connection:

            # ------------------------------------------------
            # CHECK EXISTING PROGRESS
            # ------------------------------------------------

            existing = connection.execute(
                text("""
                    SELECT
                        progress_id,
                        completed
                    FROM reading_progress
                    WHERE user_id = :user_id
                    AND story_id = :story_id
                    LIMIT 1
                """),
                {
                    "user_id": user_id,
                    "story_id": story_id
                }
            ).mappings().first()


            # ------------------------------------------------
            # CREATE COMPLETED RECORD
            # ------------------------------------------------

            if not existing:

                connection.execute(
                    text("""
                        INSERT INTO reading_progress
                        (
                            user_id,
                            story_id,
                            progress_percent,
                            completed,
                            completed_at
                        )
                        VALUES
                        (
                            :user_id,
                            :story_id,
                            100.00,
                            TRUE,
                            NOW()
                        )
                    """),
                    {
                        "user_id": user_id,
                        "story_id": story_id
                    }
                )


                connection.execute(
                    text("""
                        UPDATE stories
                        SET completion_count =
                            COALESCE(
                                completion_count,
                                0
                            ) + 1
                        WHERE story_id = :story_id
                    """),
                    {
                        "story_id": story_id
                    }
                )


                return jsonify({

                    "success": True,

                    "status":
                        "completed"

                })


            # ------------------------------------------------
            # ALREADY COMPLETED
            # ------------------------------------------------

            if existing["completed"]:

                return jsonify({

                    "success": True,

                    "status":
                        "already_completed"

                })


            # ------------------------------------------------
            # MARK COMPLETED
            # ------------------------------------------------

            connection.execute(
                text("""
                    UPDATE reading_progress
                    SET
                        progress_percent = 100.00,
                        completed = TRUE,
                        completed_at = NOW()
                    WHERE user_id = :user_id
                    AND story_id = :story_id
                """),
                {
                    "user_id": user_id,
                    "story_id": story_id
                }
            )


            # ------------------------------------------------
            # UPDATE STORY COMPLETION COUNT
            # ------------------------------------------------

            connection.execute(
                text("""
                    UPDATE stories
                    SET completion_count =
                        COALESCE(
                            completion_count,
                            0
                        ) + 1
                    WHERE story_id = :story_id
                """),
                {
                    "story_id": story_id
                }
            )


        return jsonify({

            "success": True,

            "status":
                "completed"

        })


    except Exception as e:

        print(
            "Complete story error:",
            str(e)
        )


        return jsonify({

            "success": False,

            "error":
                str(e)

        }), 500


# ============================================================
# GET READING PROGRESS
# ============================================================

@app.route(
    "/api/progress/<user_id>/<int:story_id>",
    methods=["GET"]
)
def get_reading_progress(
    user_id,
    story_id
):

    from sqlalchemy import text

    try:

        with recommender.engine.connect() as connection:

            progress = connection.execute(
                text("""
                    SELECT
                        progress_id,
                        progress_percent,
                        completed,
                        started_at,
                        last_read_at,
                        completed_at
                    FROM reading_progress
                    WHERE user_id = :user_id
                    AND story_id = :story_id
                    LIMIT 1
                """),
                {
                    "user_id": user_id,
                    "story_id": story_id
                }
            ).mappings().first()


        # ----------------------------------------------------
        # NO PROGRESS YET
        # ----------------------------------------------------

        if not progress:

            return jsonify({

                "success": True,

                "exists": False,

                "progress": {

                    "progress_percent":
                        0.0,

                    "completed":
                        False

                }

            })


        # ----------------------------------------------------
        # RETURN PROGRESS
        # ----------------------------------------------------

        return jsonify({

            "success": True,

            "exists": True,

            "progress": {

                "progress_id":
                    int(
                        progress["progress_id"]
                    ),

                "progress_percent":
                    float(
                        progress[
                            "progress_percent"
                        ]
                    ),

                "completed":
                    bool(
                        progress["completed"]
                    ),

                "started_at":
                    str(
                        progress["started_at"]
                    )
                    if progress["started_at"]
                    else None,

                "last_read_at":
                    str(
                        progress["last_read_at"]
                    )
                    if progress["last_read_at"]
                    else None,

                "completed_at":
                    str(
                        progress["completed_at"]
                    )
                    if progress["completed_at"]
                    else None

            }

        })


    except Exception as e:

        print(
            "Get progress error:",
            str(e)
        )


        return jsonify({

            "success": False,

            "error":
                str(e)

        }), 500


# ============================================================
# RUN SERVER
# ============================================================

# ============================================================
# GET USER COMPLETION RATE
# ============================================================

@app.route(
    "/api/user/<user_id>/completion-rate",
    methods=["GET"]
)
def get_user_completion_rate(user_id):

    from sqlalchemy import text

    try:

        with recommender.engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT

                        COUNT(*) AS stories_started,

                        COALESCE(
                            SUM(
                                CASE
                                    WHEN completed = TRUE
                                    THEN 1
                                    ELSE 0
                                END
                            ),
                            0
                        ) AS stories_completed,

                        COALESCE(
                            ROUND(
                                AVG(progress_percent),
                                2
                            ),
                            0
                        ) AS average_progress,

                        COALESCE(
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
                                ) * 100,
                                2
                            ),
                            0
                        ) AS completion_rate

                    FROM reading_progress

                    WHERE user_id = :user_id
                """),
                {
                    "user_id": user_id
                }
            ).mappings().first()


        return jsonify({

            "success": True,

            "user_id":
                user_id,

            "stories_started":
                int(
                    result["stories_started"]
                    or 0
                ),

            "stories_completed":
                int(
                    result["stories_completed"]
                    or 0
                ),

            "average_progress":
                float(
                    result["average_progress"]
                    or 0
                ),

            "completion_rate":
                float(
                    result["completion_rate"]
                    or 0
                )

        })


    except Exception as e:

        print(
            "Completion rate error:",
            str(e)
        )


        return jsonify({

            "success": False,

            "error":
                str(e)

        }), 500

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )