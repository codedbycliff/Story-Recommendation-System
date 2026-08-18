// =========================================================
// STORYREC FRONTEND - NEW VERSION
// =========================================================

const API_URL = "http://127.0.0.1:5000";

let currentUserId = "user001";


// =========================================================
// GET RECOMMENDATIONS
// =========================================================

async function getRecommendations() {

    const userInput =
        document.getElementById("userId");

    const loading =
        document.getElementById("loading");

    const error =
        document.getElementById("error");

    const container =
        document.getElementById("recommendations");

    const resultCount =
        document.getElementById("resultCount");


    const userId =
        userInput.value.trim();


    if (!userId) {

        error.textContent =
            "Please enter a user ID.";

        error.classList.remove("hidden");

        return;
    }


    currentUserId = userId;


    localStorage.setItem(
        "storyrec_user_id",
        userId
    );


    error.classList.add("hidden");

    loading.classList.remove("hidden");

    container.innerHTML = "";

    resultCount.textContent = "";


    try {

        const response =
            await fetch(
                `${API_URL}/api/recommendations/${encodeURIComponent(userId)}?limit=10`
            );


        const data =
            await response.json();


        if (!response.ok) {

            throw new Error(
                data.error ||
                "Unable to get recommendations."
            );
        }


        resultCount.textContent =
            `${data.count} stories`;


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
        // CREATE CARDS
        // =================================================

        data.recommendations.forEach(
            (story, index) => {

                const card =
                    document.createElement("div");


                card.className =
                    "story-card";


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
                // READ
                // =================================================

                const readButton =
                    card.querySelector(
                        ".read-button"
                    );


                readButton.addEventListener(
                    "click",
                    function(event) {

                        event.preventDefault();

                        event.stopPropagation();

                        event.stopImmediatePropagation();


                        window.location.href =
                            `story.html?user_id=${encodeURIComponent(
                                currentUserId
                            )}&story_id=${encodeURIComponent(
                                story.story_id
                            )}`;

                    }
                );


                // =================================================
                // LIKE
                // =================================================

                const likeButton =
                    card.querySelector(
                        ".like-button"
                    );


                likeButton.addEventListener(
                    "click",
                    async function(event) {

                        event.preventDefault();

                        event.stopPropagation();

                        event.stopImmediatePropagation();


                        await likeStory(
                            story.story_id,
                            likeButton
                        );

                    }
                );


                // =================================================
                // RATINGS
                // =================================================

                const stars =
                    card.querySelectorAll(
                        ".rating-star"
                    );


                stars.forEach(
                    function(star) {

                        star.addEventListener(
                            "click",
                            async function(event) {

                                event.preventDefault();

                                event.stopPropagation();

                                event.stopImmediatePropagation();


                                const rating =
                                    Number(
                                        star.dataset.rating
                                    );


                                await rateStory(
                                    story.story_id,
                                    rating,
                                    star
                                );

                            }
                        );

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


        button.textContent =
            "♥ Liked";


        button.classList.add(
            "liked-button"
        );


        console.log(
            "LIKE SUCCESS:",
            data
        );


    } catch (error) {

        button.disabled =
            false;


        console.error(
            "LIKE ERROR:",
            error
        );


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


        const starsContainer =
            clickedStar.closest(
                ".stars"
            );


        const stars =
            starsContainer.querySelectorAll(
                ".rating-star"
            );


        stars.forEach(
            function(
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
            "RATING SUCCESS:",
            data
        );


    } catch (error) {

        console.error(
            "RATING ERROR:",
            error
        );


        showError(
            error.message
        );

    }

}


// =========================================================
// ERROR
// =========================================================

function showError(
    message
) {

    const error =
        document.getElementById(
            "error"
        );


    error.textContent =
        message;


    error.classList.remove(
        "hidden"
    );


    setTimeout(
        function() {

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