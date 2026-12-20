
const API_URL = "http://127.0.0.1:8000";

// ==========================================
// 1. HTML ELEMENTS
// ==========================================

const youtubeInput = document.getElementById("youtube-url");
const loadVideoButton = document.getElementById("load-video");
const videoContainer = document.getElementById("video-container");

const questionInput = document.getElementById("question-input");
const askButton = document.getElementById("ask-button");
const chatBox = document.getElementById("chat-box");

let currentVideoId = null;


// ==========================================
// 2. EXTRACT YOUTUBE VIDEO ID
// ==========================================

function getVideoId(url) {

    try {

        const parsedUrl = new URL(url);

        if (parsedUrl.hostname.includes("youtu.be")) {
            return parsedUrl.pathname.slice(1);
        }

        if (parsedUrl.hostname.includes("youtube.com")) {
            return parsedUrl.searchParams.get("v");
        }

        return null;

    } catch {

        return null;

    }

}


// ==========================================
// 3. LOAD YOUTUBE VIDEO
// ==========================================

loadVideoButton.addEventListener("click", function () {

    const url = youtubeInput.value.trim();

    const videoId = getVideoId(url);

    if (!videoId) {

        alert("Please enter a valid YouTube URL.");

        return;

    }

    currentVideoId = videoId;

    videoContainer.innerHTML = `

        <iframe
            width="100%"
            height="300"
            src="https://www.youtube.com/embed/${videoId}"
            title="YouTube video player"
            frameborder="0"
            allowfullscreen>
        </iframe>

    `;

});


// ==========================================
// 4. ADD CHAT MESSAGE
// ==========================================

function addMessage(message, className) {

    const messageDiv = document.createElement("div");

    messageDiv.className = className;

    messageDiv.textContent = message;

    chatBox.appendChild(messageDiv);

    chatBox.scrollTop = chatBox.scrollHeight;

    return messageDiv;

}


// ==========================================
// 5. DISPLAY VIDEO TIMESTAMPS
// ==========================================

function displaySources(messageElement, sources) {

    if (!sources || sources.length === 0) {
        return;
    }

    const sourceHeading = document.createElement("p");

    sourceHeading.textContent = "Relevant video moments:";

    sourceHeading.style.marginTop = "12px";

    sourceHeading.style.fontWeight = "bold";

    messageElement.appendChild(sourceHeading);

    sources.forEach(source => {

        const link = document.createElement("a");

        const seconds = Math.floor(source.start);

        const minutes = Math.floor(seconds / 60);

        const remainingSeconds = seconds % 60;

        link.textContent =
            `${minutes}:${String(remainingSeconds).padStart(2, "0")}`;

        link.href = currentVideoId
            ? `https://www.youtube.com/watch?v=${currentVideoId}&t=${seconds}s`
            : "#";

        link.target = "_blank";

        link.rel = "noopener noreferrer";

        messageElement.appendChild(link);

    });

}


// ==========================================
// 6. ASK AI QUESTION
// ==========================================

async function askQuestion() {

    const question = questionInput.value.trim();

    if (!question) {

        alert("Please enter a question.");

        return;

    }

    // Display user question

    addMessage(question, "user-message");

    questionInput.value = "";

    // Display loading message

    const loadingMessage = addMessage(
        "Thinking... Please wait.",
        "bot-message"
    );

    askButton.disabled = true;

    try {

        // Send request to FastAPI

        const response = await fetch(`${API_URL}/ask`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            })

        });


        if (!response.ok) {

            throw new Error(
                "Failed to get an answer from the API."
            );

        }


        // Receive AI response

        const data = await response.json();


        // Display AI answer

        loadingMessage.textContent = data.answer;


        // Restart animation

        loadingMessage.classList.remove("result-reveal");

        void loadingMessage.offsetWidth;

        loadingMessage.classList.add("result-reveal");


        // Display relevant timestamps

        displaySources(
            loadingMessage,
            data.sources
        );


        // Scroll chat to latest answer

        chatBox.scrollTop = chatBox.scrollHeight;


    } catch (error) {

        loadingMessage.textContent =
            "Error connecting to the backend. Please check your API server.";

        console.error(error);

    } finally {

        askButton.disabled = false;

    }

}


// ==========================================
// 7. ASK BUTTON CLICK
// ==========================================

askButton.addEventListener("click", askQuestion);


// ==========================================
// 8. PRESS ENTER TO ASK
// ==========================================

questionInput.addEventListener("keydown", function (event) {

    if (event.key === "Enter") {

        askQuestion();

    }

});


// ==========================================
// 9. TORCHLIGHT CURSOR EFFECT
// ==========================================

document.addEventListener("mousemove", function (event) {

    document.body.style.setProperty(
        "--mouse-x",
        `${event.clientX}px`
    );

    document.body.style.setProperty(
        "--mouse-y",
        `${event.clientY}px`
    );

    document.body.classList.add("torch-active");

});


// Hide torch when mouse leaves browser window

document.addEventListener("mouseleave", function () {

    document.body.classList.remove("torch-active");

});

