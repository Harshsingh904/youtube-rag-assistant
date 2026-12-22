
// ==========================================
// 1. API CONFIGURATION
// ==========================================

const API_URL = "https://youtube-rag-assistant-9co3.vercel.app";


// ==========================================
// 2. HTML ELEMENTS
// ==========================================

const youtubeInput = document.getElementById("youtube-url");
const loadVideoButton = document.getElementById("load-video");
const videoContainer = document.getElementById("video-container");

const questionInput = document.getElementById("question-input");
const askButton = document.getElementById("ask-button");
const chatBox = document.getElementById("chat-box");

let currentVideoId = null;


// ==========================================
// 3. EXTRACT YOUTUBE VIDEO ID
// ==========================================

function getVideoId(url) {
    try {
        const parsedUrl = new URL(url);

        if (parsedUrl.hostname === "youtu.be") {
            return parsedUrl.pathname.slice(1);
        }

        if (
            parsedUrl.hostname === "youtube.com" ||
            parsedUrl.hostname === "www.youtube.com" ||
            parsedUrl.hostname === "m.youtube.com"
        ) {
            return parsedUrl.searchParams.get("v");
        }

        return null;

    } catch {
        return null;
    }
}


// ==========================================
// 4. LOAD YOUTUBE VIDEO
// ==========================================

loadVideoButton.addEventListener("click", function () {

    const url = youtubeInput.value.trim();
    const videoId = getVideoId(url);

    if (!videoId) {
        alert("Please enter a valid YouTube URL.");
        return;
    }

    currentVideoId = videoId;

    videoContainer.innerHTML = "";

    const iframe = document.createElement("iframe");

    iframe.width = "100%";
    iframe.height = "300";
    iframe.src = `https://www.youtube.com/embed/${encodeURIComponent(videoId)}`;
    iframe.title = "YouTube video player";
    iframe.allow =
        "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
    iframe.allowFullscreen = true;

    videoContainer.appendChild(iframe);

});


// ==========================================
// 5. ADD CHAT MESSAGE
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
// 6. DISPLAY VIDEO TIMESTAMPS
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

        if (currentVideoId) {

            link.href =
                `https://www.youtube.com/watch?v=${encodeURIComponent(currentVideoId)}&t=${seconds}s`;

        } else {

            link.href = "#";

        }

        link.target = "_blank";
        link.rel = "noopener noreferrer";

        link.style.display = "inline-block";
        link.style.marginRight = "12px";

        messageElement.appendChild(link);

    });

}


// ==========================================
// 7. ASK AI QUESTION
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

        // Send question to FastAPI
        const response = await fetch(`${API_URL}/ask`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            })

        });

        // Handle API errors
        if (!response.ok) {

            const errorText = await response.text();

            throw new Error(
                `API Error ${response.status}: ${errorText}`
            );

        }

        // Receive response
        const data = await response.json();

        // Display AI answer
        loadingMessage.textContent = data.answer;

        // Restart animation
        loadingMessage.classList.remove("result-reveal");

        void loadingMessage.offsetWidth;

        loadingMessage.classList.add("result-reveal");

        // Display timestamps
        displaySources(
            loadingMessage,
            data.sources
        );

        chatBox.scrollTop = chatBox.scrollHeight;

    } catch (error) {

        console.error("Backend Error:", error);

        loadingMessage.textContent =
            "Unable to connect to the backend. Please make sure the API server is running.";

    } finally {

        askButton.disabled = false;

    }

}


// ==========================================
// 8. ASK BUTTON CLICK
// ==========================================

askButton.addEventListener("click", askQuestion);


// ==========================================
// 9. PRESS ENTER TO ASK
// ==========================================

questionInput.addEventListener("keydown", function (event) {

    if (event.key === "Enter" && !event.shiftKey) {

        event.preventDefault();

        askQuestion();

    }

});


// ==========================================
// 10. TORCHLIGHT CURSOR EFFECT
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

