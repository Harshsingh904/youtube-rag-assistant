
// ============================================
// YOUTUBE RAG ASSISTANT
// Complete Frontend JavaScript
// ============================================

const API_URL = window.location.origin;

// ============================================
// DOM ELEMENTS
// ============================================

const youtubeUrlInput = document.getElementById("youtube-url");
const loadVideoButton = document.getElementById("load-video");
const ingestVideoButton = document.getElementById("ingest-video");
const ingestStatus = document.getElementById("ingest-status");

const videoContainer = document.getElementById("video-container");
const videoLabel = document.getElementById("video-label");
const videoSelect = document.getElementById("video-select");

const chatBox = document.getElementById("chat-box");
const questionInput = document.getElementById("question-input");
const askButton = document.getElementById("ask-button");

let currentVideoId = null;

// ============================================
// VIDEO ID EXTRACTION
// ============================================

function getVideoId(url) {
    try {
        const parsedUrl = new URL(url);

        if (parsedUrl.hostname.includes("youtu.be")) {
            return parsedUrl.pathname.slice(1);
        }

        if (parsedUrl.searchParams.get("v")) {
            return parsedUrl.searchParams.get("v");
        }

        const parts = parsedUrl.pathname.split("/");

        if (
            parts.includes("shorts") ||
            parts.includes("embed") ||
            parts.includes("live")
        ) {
            return parts[parts.indexOf("shorts") + 1] ||
                parts[parts.indexOf("embed") + 1] ||
                parts[parts.indexOf("live") + 1];
        }

        return null;
    } catch {
        return null;
    }
}

// ============================================
// VIDEO PLAYER
// ============================================

function loadVideo(videoId) {
    if (!videoId) return;

    currentVideoId = videoId;

    videoContainer.innerHTML = "";

    const iframe = document.createElement("iframe");

    iframe.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(videoId)}`;
    iframe.title = "YouTube video player";
    iframe.allow =
        "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
    iframe.allowFullscreen = true;

    videoContainer.appendChild(iframe);

    videoLabel.textContent = "VIDEO SELECTED";

    if (videoSelect) {
        const exists = Array.from(videoSelect.options).some(
            option => option.value === videoId
        );

        if (exists) {
            videoSelect.value = videoId;
        }
    }
}

// ============================================
// STATUS MESSAGE
// ============================================

function showStatus(message, type = "info") {
    if (!ingestStatus) return;

    ingestStatus.textContent = message;
    ingestStatus.dataset.type = type;
}

// ============================================
// ADD VIDEO TO SELECTOR
// ============================================

function addVideoToSelector(videoId, title) {
    if (!videoSelect || !videoId) return;

    let option = Array.from(videoSelect.options).find(
        item => item.value === videoId
    );

    if (!option) {
        option = document.createElement("option");
        option.value = videoId;
        videoSelect.appendChild(option);
    }

    option.textContent = title || videoId;
}

// ============================================
// INGEST YOUTUBE VIDEO
// ============================================

async function ingestVideo() {
    const url = youtubeUrlInput.value.trim();

    if (!url) {
        showStatus("Please enter a YouTube URL.", "error");
        return;
    }

    const videoId = getVideoId(url);

    if (!videoId) {
        showStatus("Please enter a valid YouTube URL.", "error");
        return;
    }

    ingestVideoButton.disabled = true;
    ingestVideoButton.textContent = "Processing...";

    showStatus("Extracting transcript and creating embeddings...", "loading");

    try {
        const response = await fetch(`${API_URL}/ingest`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                video_url: url
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Video ingestion failed.");
        }

        const indexedVideoId = data.video_id || videoId;
        const title = data.title || "YouTube Video";

        const chunks =
            data.chunks_indexed ??
            data.chunks ??
            data.count ??
            0;

        addVideoToSelector(indexedVideoId, title);

        loadVideo(indexedVideoId);

        showStatus(
            `Successfully indexed ${chunks} transcript chunks!`,
            "success"
        );

        youtubeUrlInput.value = "";

    } catch (error) {
        console.error("Ingestion error:", error);
        showStatus(error.message || "Something went wrong.", "error");
    } finally {
        ingestVideoButton.disabled = false;
        ingestVideoButton.textContent = "＋ Ingest to knowledge base";
    }
}

// ============================================
// VIDEO SELECTOR
// ============================================

if (videoSelect) {
    videoSelect.addEventListener("change", () => {
        const selectedVideo = videoSelect.value;

        if (!selectedVideo) {
            currentVideoId = null;

            videoLabel.textContent = "ALL INDEXED SOURCES";

            videoContainer.innerHTML = `
                <div class="video-placeholder">
                    <p>Select a video from the library to watch it here.</p>
                </div>
            `;

            return;
        }

        loadVideo(selectedVideo);
    });
}

// ============================================
// FORMAT TIMESTAMP
// ============================================

function formatTime(seconds) {
    const totalSeconds = Math.max(0, Math.floor(Number(seconds) || 0));

    const hours = Math.floor(totalSeconds / 3600);
    const minutes = Math.floor((totalSeconds % 3600) / 60);
    const remainingSeconds = totalSeconds % 60;

    if (hours > 0) {
        return `${hours}:${String(minutes).padStart(2, "0")}:${String(remainingSeconds).padStart(2, "0")}`;
    }

    return `${minutes}:${String(remainingSeconds).padStart(2, "0")}`;
}

// ============================================
// AI THINKING ANIMATION
// ============================================

function createThinkingMessage() {
    const message = document.createElement("div");
    message.className = "message assistant";

    const label = document.createElement("div");
    label.className = "message-label";
    label.textContent = "AI ASSISTANT";

    const thinking = document.createElement("div");
    thinking.className = "ai-thinking";

    const text = document.createElement("span");
    text.textContent = "Searching lecture knowledge";

    const dots = document.createElement("div");
    dots.className = "thinking-dots";

    for (let i = 0; i < 3; i++) {
        const dot = document.createElement("span");
        dots.appendChild(dot);
    }

    thinking.appendChild(text);
    thinking.appendChild(dots);

    message.appendChild(label);
    message.appendChild(thinking);

    chatBox.appendChild(message);
    chatBox.scrollTop = chatBox.scrollHeight;

    return message;
}

// ============================================
// ADD CHAT MESSAGE
// ============================================

function addMessage(role, content, sources = []) {
    const message = document.createElement("div");
    message.className = `message ${role}`;

    const label = document.createElement("div");
    label.className = "message-label";
    label.textContent = role === "user" ? "YOU" : "AI ASSISTANT";

    const body = document.createElement("div");
    body.className = "message-content";
    body.textContent = content;

    message.appendChild(label);
    message.appendChild(body);

    // Copy answer button
    if (role === "assistant") {
        const actions = document.createElement("div");
        actions.className = "answer-actions";

        const copyButton = document.createElement("button");
        copyButton.className = "copy-answer";
        copyButton.textContent = "Copy answer";

        copyButton.addEventListener("click", async () => {
            try {
                await navigator.clipboard.writeText(content);

                copyButton.textContent = "Copied!";

                setTimeout(() => {
                    copyButton.textContent = "Copy answer";
                }, 1500);

            } catch (error) {
                console.error("Clipboard error:", error);
                copyButton.textContent = "Copy failed";
            }
        });

        actions.appendChild(copyButton);
        message.appendChild(actions);
    }

    if (sources.length > 0) {
        addSources(message, sources);
    }

    chatBox.appendChild(message);
    chatBox.scrollTop = chatBox.scrollHeight;

    return message;
}

// ============================================
// SOURCE CARDS
// ============================================

function addSources(message, sources) {
    const heading = document.createElement("div");
    heading.className = "source-heading";
    heading.textContent = `GROUNDING SOURCES · ${sources.length}`;

    const list = document.createElement("div");
    list.className = "source-list";

    sources.forEach(source => {
        const videoId = source.video_id || currentVideoId;

        if (!videoId) return;

        const start = Math.max(
            0,
            Math.floor(Number(source.start) || 0)
        );

        const end = Math.max(
            start,
            Math.floor(Number(source.end) || start)
        );

        const link = document.createElement("a");

        link.className = "source-card";
        link.href = `https://www.youtube.com/watch?v=${encodeURIComponent(videoId)}&t=${start}s`;
        link.target = "_blank";
        link.rel = "noopener noreferrer";

        const top = document.createElement("div");
        top.className = "source-card-top";

        const title = document.createElement("span");
        title.className = "source-video-title";
        title.textContent = source.title || "YouTube Lecture";

        const timestamp = document.createElement("span");
        timestamp.className = "source-timestamp";

        timestamp.textContent =
            `${formatTime(start)}${end > start ? ` – ${formatTime(end)}` : ""} ↗`;

        top.appendChild(title);
        top.appendChild(timestamp);

        const excerpt = document.createElement("div");
        excerpt.className = "source-excerpt";

        const sourceText =
            source.text ||
            "Open this timestamp to view the relevant lecture segment.";

        excerpt.textContent =
            sourceText.length > 180
                ? sourceText.slice(0, 180) + "..."
                : sourceText;

        link.appendChild(top);
        link.appendChild(excerpt);

        list.appendChild(link);
    });

    if (list.children.length > 0) {
        message.appendChild(heading);
        message.appendChild(list);
    }
}

// ============================================
// ASK AI QUESTION
// ============================================

async function askQuestion() {
    const question = questionInput.value.trim();

    if (!question) return;

    // Display user's question
    addMessage("user", question);

    questionInput.value = "";

    askButton.disabled = true;
    askButton.textContent = "...";

    // Display thinking animation
    const thinkingMessage = createThinkingMessage();

    try {
        const response = await fetch(`${API_URL}/ask`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question,
                video_id: currentVideoId || null
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to get an answer.");
        }

        thinkingMessage.remove();

        const answer =
            data.answer ||
            data.response ||
            "I couldn't generate an answer.";

        const sources = data.sources || [];

        addMessage("assistant", answer, sources);

    } catch (error) {
        console.error("Question error:", error);

        thinkingMessage.remove();

        addMessage(
            "assistant",
            `Sorry, something went wrong: ${error.message}`
        );

    } finally {
        askButton.disabled = false;
        askButton.textContent = "↑";

        questionInput.focus();
    }
}

// ============================================
// SUGGESTED QUESTIONS
// ============================================

document.querySelectorAll(".suggestion").forEach(button => {
    button.addEventListener("click", () => {
        questionInput.value = button.textContent.trim();
        askQuestion();
    });
});

// ============================================
// LIBRARY VIDEO CARDS
// ============================================

document.querySelectorAll(".library-card").forEach(card => {
    card.addEventListener("click", () => {
        const videoId = card.dataset.video;

        if (!videoId) return;

        loadVideo(videoId);

        if (videoSelect) {
            videoSelect.value = videoId;
        }

        document.getElementById("workspace")?.scrollIntoView({
            behavior: "smooth"
        });
    });
});

// ============================================
// EVENT LISTENERS
// ============================================

if (loadVideoButton) {
    loadVideoButton.addEventListener("click", () => {
        const url = youtubeUrlInput.value.trim();
        const videoId = getVideoId(url);

        if (!videoId) {
            showStatus("Please enter a valid YouTube URL.", "error");
            return;
        }

        loadVideo(videoId);
        showStatus("Video loaded. You can now ingest it.", "success");
    });
}

if (ingestVideoButton) {
    ingestVideoButton.addEventListener("click", ingestVideo);
}

if (askButton) {
    askButton.addEventListener("click", askQuestion);
}

if (questionInput) {
    questionInput.addEventListener("keydown", event => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            askQuestion();
        }
    });
}

// ============================================
// TORCH SPOTLIGHT CURSOR
// ============================================

const torch = document.querySelector(".torch-cursor");

let mouseX = window.innerWidth / 2;
let mouseY = window.innerHeight / 2;
let torchX = mouseX;
let torchY = mouseY;

if (torch) {
    // Use pointer events so mouse and pen movement are tracked consistently.
    window.addEventListener("pointermove", event => {
        if (event.pointerType === "touch") return;

        mouseX = event.clientX;
        mouseY = event.clientY;

        // Move both spotlight layers through the shared CSS variables.
        document.documentElement.style.setProperty("--torch-x", `${mouseX}px`);
        document.documentElement.style.setProperty("--torch-y", `${mouseY}px`);
    }, { passive: true });

    // Smoothly follow the pointer while preserving the cursor's center point.
    function animateTorch() {
        torchX += (mouseX - torchX) * 0.2;
        torchY += (mouseY - torchY) * 0.2;

        torch.style.transform =
            `translate3d(${torchX}px, ${torchY}px, 0) translate(-50%, -50%)`;

        window.requestAnimationFrame(animateTorch);
    }

    animateTorch();

    // Match the CSS class name so the hover enlargement works.
    document.querySelectorAll(
        "button, a, input, textarea, select, .library-card"
    ).forEach(element => {
        element.addEventListener("pointerenter", () => {
            torch.classList.add("hovering");
        });

        element.addEventListener("pointerleave", () => {
            torch.classList.remove("hovering");
        });
    });
}

// ============================================
// THREE.JS PARTICLE BACKGROUND
// ============================================

function initializeParticles() {
    const canvas = document.getElementById("space-canvas");

    if (!canvas || typeof THREE === "undefined") return;

    const scene = new THREE.Scene();

    const camera = new THREE.PerspectiveCamera(
        75,
        window.innerWidth / window.innerHeight,
        0.1,
        1000
    );

    camera.position.z = 5;

    const renderer = new THREE.WebGLRenderer({
        canvas: canvas,
        alpha: true,
        antialias: true
    });

    renderer.setPixelRatio(
        Math.min(window.devicePixelRatio, 2)
    );

    renderer.setSize(
        window.innerWidth,
        window.innerHeight
    );

    const particleCount = 850;

    const geometry = new THREE.BufferGeometry();

    const positions = new Float32Array(particleCount * 3);

    for (let i = 0; i < particleCount * 3; i++) {
        positions[i] = (Math.random() - 0.5) * 18;
    }

    geometry.setAttribute(
        "position",
        new THREE.BufferAttribute(positions, 3)
    );

    const material = new THREE.PointsMaterial({
        size: 0.012,
        transparent: true,
        opacity: 0.7,
        color: 0x9bb5ff,
        sizeAttenuation: true
    });

    const particles = new THREE.Points(geometry, material);

    scene.add(particles);

    function animate() {
        requestAnimationFrame(animate);

        particles.rotation.y += 0.00035;
        particles.rotation.x += 0.00015;

        renderer.render(scene, camera);
    }

    animate();

    window.addEventListener("resize", () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();

        renderer.setSize(
            window.innerWidth,
            window.innerHeight
        );

        renderer.setPixelRatio(
            Math.min(window.devicePixelRatio, 2)
        );
    });
}

// ============================================
// GSAP HERO ANIMATIONS
// ============================================

function initializeAnimations() {
    if (typeof gsap === "undefined") return;

    gsap.from(".hero-copy > *", {
        opacity: 0,
        y: 35,
        duration: 1,
        stagger: 0.15,
        ease: "power3.out"
    });

    gsap.from(".orb-stage", {
        opacity: 0,
        scale: 0.75,
        duration: 1.4,
        delay: 0.3,
        ease: "power3.out"
    });
}

// ============================================
// INITIALIZE APPLICATION
// ============================================

document.addEventListener("DOMContentLoaded", () => {
    console.log("YouTube RAG Assistant initialized.");

    initializeParticles();
    initializeAnimations();
});
