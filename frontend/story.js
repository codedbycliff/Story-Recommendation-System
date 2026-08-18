// =========================================================
// CONFIGURATION
// =========================================================

const API_URL =
    "http://127.0.0.1:5000";


// =========================================================
// GLOBAL VARIABLES
// =========================================================

let currentStoryId = null;

let currentUserId =
    localStorage.getItem(
        "storyrec_user_id"
    ) || "user001";

let progressUpdateTimer = null;

let lastSavedProgress = 0;


// =========================================================
// LOAD STORY
// =========================================================

async function loadStory() {

    const params =
        new URLSearchParams(
            window.location.search
        );


    const storyId =
        params.get("story_id");


    const userId =
        params.get("user_id");


    // -------------------------------------------------------
    // Use user_id from URL if provided
    // -------------------------------------------------------

    if (userId) {

        currentUserId =
            userId;

        localStorage.setItem(
            "storyrec_user_id",
            currentUserId
        );

    }


    const loading =
        document.getElementById(
            "storyLoading"
        );


    const error =
        document.getElementById(
            "storyError"
        );


    const reader =
        document.getElementById(
            "storyReader"
        );


    // -------------------------------------------------------
    // CHECK STORY ID
    // -------------------------------------------------------

    if (!storyId) {

        if (loading) {

            loading.classList.add(
                "hidden"
            );

        }


        if (error) {

            error.textContent =
                "No story ID was provided.";

            error.classList.remove(
                "hidden"
            );

        }


        return;
    }


    currentStoryId =
        Number(storyId);


    // -------------------------------------------------------
    // VALIDATE STORY ID
    // -------------------------------------------------------

    if (
        !Number.isInteger(
            currentStoryId
        ) ||
        currentStoryId <= 0
    ) {

        if (loading) {

            loading.classList.add(
                "hidden"
            );

        }


        if (error) {

            error.textContent =
                "Invalid story ID.";

            error.classList.remove(
                "hidden"
            );

        }


        return;
    }


    try {

        // ===================================================
        // LOAD STORY
        // ===================================================

        const response =
            await fetch(
                `${API_URL}/api/stories/${currentStoryId}`
            );


        const data =
            await response.json();


        // ---------------------------------------------------
        // HANDLE API ERROR
        // ---------------------------------------------------

        if (!response.ok) {

            throw new Error(
                data.error ||
                "Unable to load story."
            );

        }


        // ===================================================
        // GET STORY OBJECT
        // ===================================================

        const story =
            data.story;


        if (!story) {

            throw new Error(
                "Story data was not returned by the server."
            );

        }


        // ===================================================
        // DISPLAY STORY INFORMATION
        // ===================================================

        const titleElement =
            document.getElementById(
                "storyTitle"
            );


        const authorElement =
            document.getElementById(
                "storyAuthor"
            );


        const categoryElement =
            document.getElementById(
                "storyCategory"
            );


        if (titleElement) {

            titleElement.textContent =
                story.title ||
                "Untitled Story";

        }


        if (authorElement) {

            authorElement.textContent =
                `By ${
                    story.author ||
                    "Unknown"
                }`;

        }


        if (categoryElement) {

            categoryElement.textContent =
                story.category ||
                "Unknown";

        }


        // ===================================================
        // DISPLAY STORY CONTENT
        // ===================================================

        const storyContent =
            document.getElementById(
                "storyContent"
            );


        if (storyContent) {

            storyContent.textContent =
                story.content ||
                "Story content unavailable.";

        }


        // ===================================================
        // SHOW READER
        // ===================================================

        if (loading) {

            loading.classList.add(
                "hidden"
            );

        }


        if (reader) {

            reader.classList.remove(
                "hidden"
            );

        }


        // ===================================================
        // START / LOAD PROGRESS
        // ===================================================

        await startReadingProgress();


        // ===================================================
        // TRACK SCROLLING
        // ===================================================

        window.addEventListener(
            "scroll",
            handleScroll
        );


        // ===================================================
        // INITIAL PROGRESS CALCULATION
        // ===================================================

        updateProgressDisplay();


    } catch (errorObject) {

        console.error(
            "Story loading error:",
            errorObject
        );


        if (loading) {

            loading.classList.add(
                "hidden"
            );

        }


        if (error) {

            error.textContent =
                errorObject.message ||
                "Unable to load story.";

            error.classList.remove(
                "hidden"
            );

        }

    }

}


// =========================================================
// START READING PROGRESS
// =========================================================

async function startReadingProgress() {

    try {

        const response =
            await fetch(
                `${API_URL}/api/progress/start`,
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
                            currentStoryId

                    })

                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            throw new Error(
                data.error ||
                "Unable to start reading progress."
            );

        }


        // ---------------------------------------------------
        // LOAD EXISTING PROGRESS
        // ---------------------------------------------------

        const savedProgress =
            Number(
                data.progress
                    ?.progress_percent ||
                0
            );


        lastSavedProgress =
            savedProgress;


        updateProgressBar(
            savedProgress
        );


        // ---------------------------------------------------
        // ALREADY COMPLETED
        // ---------------------------------------------------

        if (
            data.progress?.completed
        ) {

            updateProgressBar(
                100
            );


            disableCompleteButton();

        }


        console.log(
            "Reading progress started:",
            data
        );


    } catch (error) {

        console.error(
            "Progress start error:",
            error
        );

    }

}


// =========================================================
// HANDLE SCROLL
// =========================================================

function handleScroll() {

    updateProgressDisplay();


    // -------------------------------------------------------
    // DEBOUNCE DATABASE UPDATE
    // -------------------------------------------------------

    clearTimeout(
        progressUpdateTimer
    );


    progressUpdateTimer =
        setTimeout(
            () => {

                saveCurrentProgress();

            },
            800
        );

}


// =========================================================
// CALCULATE READING PROGRESS
// =========================================================

function calculateReadingProgress() {

    const content =
        document.getElementById(
            "storyContent"
        );


    if (!content) {

        return 0;

    }


    const contentTop =
        content.offsetTop;


    const contentHeight =
        content.offsetHeight;


    const viewportHeight =
        window.innerHeight;


    const scrollPosition =
        window.scrollY;


    const readingStart =
        Math.max(
            0,
            contentTop - 50
        );


    const readingEnd =
        Math.max(
            readingStart + 1,
            contentTop +
            contentHeight -
            viewportHeight
        );


    let progress =
        (
            (
                scrollPosition -
                readingStart
            )
            /
            (
                readingEnd -
                readingStart
            )
        ) * 100;


    progress =
        Math.max(
            0,
            Math.min(
                100,
                progress
            )
        );


    return progress;

}


// =========================================================
// UPDATE PROGRESS DISPLAY
// =========================================================

function updateProgressDisplay() {

    const progress =
        calculateReadingProgress();


    updateProgressBar(
        progress
    );

}


// =========================================================
// UPDATE PROGRESS BAR
// =========================================================

function updateProgressBar(
    progress
) {

    progress =
        Math.max(
            0,
            Math.min(
                100,
                Number(progress)
            )
        );


    const progressBar =
        document.getElementById(
            "readingProgressBar"
        );


    const progressText =
        document.getElementById(
            "readingProgressText"
        );


    if (progressBar) {

        progressBar.style.width =
            `${progress}%`;

    }


    if (progressText) {

        progressText.textContent =
            `${Math.round(progress)}%`;

    }

}


// =========================================================
// SAVE CURRENT PROGRESS
// =========================================================

async function saveCurrentProgress() {

    const progress =
        calculateReadingProgress();


    // -------------------------------------------------------
    // Don't send tiny changes
    // -------------------------------------------------------

    if (
        progress <
        lastSavedProgress + 1
    ) {

        return;

    }


    if (!currentStoryId) {

        return;

    }


    try {

        const response =
            await fetch(
                `${API_URL}/api/progress/update`,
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
                            currentStoryId,

                        progress_percent:
                            progress

                    })

                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            throw new Error(
                data.error ||
                "Unable to save reading progress."
            );

        }


        lastSavedProgress =
            Number(
                data.progress
                    ?.progress_percent ||
                progress
            );


        console.log(
            "Reading progress saved:",
            lastSavedProgress
        );


    } catch (error) {

        console.error(
            "Progress update error:",
            error
        );

    }

}


// =========================================================
// MARK STORY COMPLETE
// =========================================================

async function markComplete() {

    const button =
        document.getElementById(
            "completeButton"
        );


    if (!currentStoryId) {

        return;

    }


    try {

        if (button) {

            button.disabled =
                true;

            button.textContent =
                "Saving...";

        }


        const response =
            await fetch(
                `${API_URL}/api/progress/complete`,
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
                            currentStoryId

                    })

                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            throw new Error(
                data.error ||
                "Unable to mark story as complete."
            );

        }


        // ---------------------------------------------------
        // UPDATE UI
        // ---------------------------------------------------

        updateProgressBar(
            100
        );


        if (button) {

            button.textContent =
                "✓ Story Completed";

            button.classList.add(
                "completed-button"
            );

        }


        lastSavedProgress =
            100;


        console.log(
            "Story completion saved:",
            data
        );


    } catch (error) {

        console.error(
            "Completion error:",
            error
        );


        if (button) {

            button.disabled =
                false;

            button.textContent =
                "✓ Mark as Complete";

        }


        const errorElement =
            document.getElementById(
                "storyError"
            );


        if (errorElement) {

            errorElement.textContent =
                error.message;

            errorElement.classList.remove(
                "hidden"
            );

        }

    }

}


// =========================================================
// LIKE STORY
// =========================================================

async function likeStory() {

    if (!currentStoryId) {

        return;

    }


    const button =
        document.getElementById(
            "likeButton"
        );


    try {

        if (button) {

            button.disabled =
                true;

            button.textContent =
                "Liking...";

        }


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
                            currentStoryId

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


        if (button) {

            button.textContent =
                "❤️ Liked";

            button.classList.add(
                "liked-button"
            );

        }


        console.log(
            "Story liked:",
            data
        );


    } catch (error) {

        console.error(
            "Like error:",
            error
        );


        if (button) {

            button.disabled =
                false;

            button.textContent =
                "❤️ Like";

        }


        const errorElement =
            document.getElementById(
                "storyError"
            );


        if (errorElement) {

            errorElement.textContent =
                error.message;

            errorElement.classList.remove(
                "hidden"
            );

        }

    }

}


// =========================================================
// DISABLE COMPLETE BUTTON
// =========================================================

function disableCompleteButton() {

    const button =
        document.getElementById(
            "completeButton"
        );


    if (!button) {

        return;

    }


    button.disabled =
        true;


    button.textContent =
        "✓ Story Completed";


    button.classList.add(
        "completed-button"
    );

}


// =========================================================
// GO BACK
// =========================================================

function goBack() {

    window.location.href =
        `index.html?user_id=${encodeURIComponent(
            currentUserId
        )}`;

}


// =========================================================
// SAVE PROGRESS BEFORE LEAVING
// =========================================================

window.addEventListener(
    "beforeunload",
    () => {

        clearTimeout(
            progressUpdateTimer
        );

    }
);


// =========================================================
// START APPLICATION
// =========================================================

loadStory();