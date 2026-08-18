// =========================================================
// CONFIGURATION
// =========================================================

const API_URL = "http://127.0.0.1:5000";


// =========================================================
// CURRENT USER
// =========================================================

let currentUserId =
    localStorage.getItem("storyrec_user_id") ||
    "user001";


// =========================================================
// GET RECOMMENDATIONS
// =========================================================

async function getRecommendations() {

    const userId =
        document
            .getElementById("userId")
            .value
            .trim();

    const loading =
        document.getElementById("loading");

    const error =
        document.getElementById("error");

    const container =
        document.getElementById("recommendations");

    const resultCount =
        document.getElementById("resultCount");


    // =====================================================
    // VALIDATE USER ID
    // =====================================================

    if (!userId) {

        error.textContent =
            "Please enter a user ID.";

        error.classList.remove("hidden");

        return;
    }


    // =====================================================
    // SAVE USER
    // =====================================================

    currentUserId = userId;

    localStorage.setItem(
        "storyrec_user_id",
        currentUserId
    );


    // =====================================================
    // RESET UI
    // =====================================================

    error.classList.add("hidden");

    loading.classList.remove("hidden");

    container.innerHTML = "";

    resultCount.textContent = "";


    try {

        // =================================================
        // CALL API
        // =================================================

        const response =
            await fetch(
                `${API_URL}/api/recommendations/${encodeURIComponent(userId)}?limit=10`
            );


        const data =
            await response.json();


        // =================================================
        // API ERROR
        // =================================================

        if (!response.ok) {

            throw new Error(
                data.error ||
                "Unable to get recommendations."
            );
        }


        // =================================================
        // COUNT
        // =================================================

        resultCount.textContent =
            `${data.count} stories`;


        // =================================================
        // NO RESULTS
        // =================================================

        if (
            !data.recommendations ||
            data.recommendations.length === 0
        ) {

            container.innerHTML = `

                <div class="story-card">

                    <h3>
                        No recommendations found
                    </h3>

                    <p>
                        This user may not have enough
                        interaction history yet.
                    </p>

                </div>

            `;

            return;
        }


        // =================================================
        // CREATE STORY CARDS
        // =================================================

        data.recommendations.forEach(
            (story, index) => {

                const card =
                    document.createElement("div");


                card.className =
                    "story-card";


                // IMPORTANT:
                // The card itself has NO click event.
                // Only the individual buttons work.


                card.innerHTML = `

                    <div class="story-number">
                        #${index + 1}
                    </div>


                    <div class="story-title">
                        ${escapeHTML(story.title)}
                    </div>


                    <div class="story-author">
                        By ${escapeHTML(story.author)}
                    </div>


                    <div class="story-category">
                        ${escapeHTML(story.category)}
                    </div>


                    <!-- ================================= -->
                    <!-- ACTION BUTTONS -->
                    <!-- ================================= -->

                    <div class="interaction-buttons">


                        <button
                            type="button"
                            class="read-button"
                        >
                            📖 Read
                        </button>


                        <button
                            type="button"
                            class="like-button"
                        >
                            ♡ Like
                        </button>


                    </div>


                    <!-- ================================= -->
                    <!-- RATING -->
                    <!-- ================================= -->

                    <div class="rating-section">

                        <div class="rating-label">
                            Your Rating
                        </div>


                        <div class="stars">

                            <button
                                type="button"
                                class="rating-star"
                                data-rating="1"
                            >
                                ☆
                            </button>


                            <button
                                type="button"
                                class="rating-star"
                                data-rating="2"
                            >
                                ☆
                            </button>


                            <button
                                type="button"
                                class="rating-star"
                                data-rating="3"
                            >
                                ☆
                            </button>


                            <button
                                type="button"
                                class="rating-star"
                                data-rating="4"
                            >
                                ☆
                            </button>


                            <button
                                type="button"
                                class="rating-star"
                                data-rating="5"
                            >
                                ☆
                            </button>

                        </div>

                    </div>


                    <!-- ================================= -->
                    <!-- MODEL SCORES -->
                    <!-- ================================= -->

                    <div class="story-score">

                        SBERT Similarity:

                        <strong>
                            ${Number(
                                story.sbert_similarity
                            ).toFixed(3)}
                        </strong>

                        <br>

                        Ranking Score:

                        <strong>
                            ${Number(
                                story.ranking_score
                            ).toFixed(3)}
                        </strong>

                    </div>

                `;


                // =================================================
                // GET BUTTONS
                // =================================================

                const readButton =
                    card.querySelector(
                        ".read-button"
                    );


                const likeButton =
                    card.querySelector(
                        ".like-button"
                    );


                const starButtons =
                    card.querySelectorAll(
                        ".rating-star"
                    );


                // =================================================
                // READ BUTTON
                // =================================================

                readButton.onclick =
                    function () {

                        openStory(
                            story.story_id
                        );

                    };


                // =================================================
                // LIKE BUTTON
                // =================================================

                likeButton.onclick =
                    function () {

                        likeStory(
                            story.story_id,
                            likeButton
                        );

                    };


                // =================================================
                // RATING BUTTONS
                // =================================================

                starButtons.forEach(
                    function (starButton) {

                        starButton.onclick =
                            function () {

                                const rating =
                                    Number(
                                        starButton.dataset.rating
                                    );


                                rateStory(
                                    story.story_id,
                                    rating,
                                    starButton
                                );

                            };

                    }
                );


                // =================================================
                // ADD CARD
                // =================================================

                container.appendChild(
                    card
                );

            }
        );


    } catch (errorObject) {

        console.error(
            "Recommendation error:",
            errorObject
        );


        error.textContent =
            errorObject.message ||
            "Something went wrong.";


        error.classList.remove(
            "hidden"
        );


    } finally {

        loading.classList.add(
            "hidden"
        );

    }

}


// =========================================================
// OPEN STORY
// =========================================================

function openStory(
    storyId
) {

    localStorage.setItem(
        "storyrec_user_id",
        currentUserId
    );


    window.location.href =
        `story.html?user_id=${encodeURIComponent(
            currentUserId
        )}&story_id=${encodeURIComponent(
            storyId
        )}`;

}


// =========================================================
// LIKE STORY
// =========================================================

async function likeStory(
    storyId,
    button
) {

    try {

        button.disabled =
            true;


        const response =
            await fetch(
                `${API_URL}/api/interactions/like`,
                {

                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({

                        user_id:
                            currentUserId,

                        story_id:
                            Number(storyId)

                    })

                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            throw new Error(
                data.error ||
                "Unable to like story."
            );

        }


        // =================================================
        // SUCCESS
        // =================================================

        button.textContent =
            "♥ Liked";


        button.classList.add(
            "liked-button"
        );


        button.disabled =
            true;


        console.log(
            "Like successful:",
            data
        );


    } catch (error) {

        console.error(
            "Like error:",
            error
        );


        button.disabled =
            false;


        showError(
            error.message
        );

    }

}


// =========================================================
// RATE STORY
// =========================================================

async function rateStory(
    storyId,
    rating,
    clickedStar
) {

    try {

        // =================================================
        // SEND RATING
        // =================================================

        const response =
            await fetch(
                `${API_URL}/api/interactions/rating`,
                {

                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({

                        user_id:
                            currentUserId,

                        story_id:
                            Number(storyId),

                        rating:
                            Number(rating)

                    })

                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            throw new Error(
                data.error ||
                "Unable to save rating."
            );

        }


        // =================================================
        // FIND STAR CONTAINER
        // =================================================

        const starsContainer =
            clickedStar.closest(
                ".stars"
            );


        const stars =
            starsContainer.querySelectorAll(
                ".rating-star"
            );


        // =================================================
        // UPDATE STARS
        // =================================================

        stars.forEach(
            function (
                star,
                index
            ) {

                if (
                    index <
                    rating
                ) {

                    star.textContent =
                        "★";

                    star.classList.add(
                        "selected-star"
                    );

                } else {

                    star.textContent =
                        "☆";

                    star.classList.remove(
                        "selected-star"
                    );

                }

            }
        );


        console.log(
            "Rating successful:",
            data
        );


    } catch (error) {

        console.error(
            "Rating error:",
            error
        );


        showError(
            error.message
        );

    }

}


// =========================================================
// SHOW ERROR
// =========================================================

function showError(
    message
) {

    const error =
        document.getElementById(
            "error"
        );


    if (!error) {

        return;

    }


    error.textContent =
        message;


    error.classList.remove(
        "hidden"
    );


    setTimeout(
        function () {

            error.classList.add(
                "hidden"
            );

        },
        4000
    );

}


// =========================================================
// HTML ESCAPING
// =========================================================

function escapeHTML(
    value
) {

    return String(
        value
    )

        .replace(
            /&/g,
            "&amp;"
        )

        .replace(
            /</g,
            "&lt;"
        )

        .replace(
            />/g,
            "&gt;"
        )

        .replace(
            /"/g,
            "&quot;"
        )

        .replace(
            /'/g,
            "&#039;"
        );

}