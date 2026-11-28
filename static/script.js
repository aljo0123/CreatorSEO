function showToast(message) {
    const toast = document.createElement("div");
    toast.className = "toast";
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(function () { toast.classList.add("visible"); }, 10);
    setTimeout(function () {
        toast.classList.remove("visible");
        setTimeout(function () { toast.remove(); }, 300);
    }, 2200);
}

function copyText(text) {
    navigator.clipboard.writeText(text)
        .then(function () {
            showToast("Copied to clipboard");
        })
        .catch(function () {
            showToast("Could not copy text");
        });
}


function showLoading(message = "Generating AI content...") {

    const loadingScreen = document.getElementById("loading-screen");
    const loadingText = document.getElementById("loading-text");

    if (loadingText) {
        loadingText.innerText = message;
    }

    if (loadingScreen) {
        loadingScreen.classList.add("active");
    }

    document.body.style.overflow = "hidden";
}


function hideLoading() {

    const loadingScreen = document.getElementById("loading-screen");

    if (loadingScreen) {
        loadingScreen.classList.remove("active");
    }

    document.body.style.overflow = "";
}


window.addEventListener("pageshow", function () {
    hideLoading();
});


document.addEventListener("submit", function (event) {

    const form = event.target;

    if (!form) {
        return;
    }

    if (form.dataset.noLoading === "true") {
        return;
    }

    const button = form.querySelector("button[type='submit']");

    if (button) {
        button.disabled = true;
        button.style.opacity = "0.7";
        button.style.cursor = "wait";
    }

    showLoading("Generating AI content...");
});


document.addEventListener("click", function (event) {

    const link = event.target.closest("a");

    if (!link) {
        return;
    }

    const href = link.getAttribute("href");

    if (!href) {
        return;
    }

    if (
        href.startsWith("#") ||
        href.startsWith("javascript:") ||
        href.startsWith("mailto:") ||
        href.startsWith("tel:")
    ) {
        return;
    }

    if (
        link.target === "_blank" ||
        link.hasAttribute("download")
    ) {
        return;
    }

    showLoading("Loading...");
});


const chatForm = document.querySelector(".chat-card form");

if (chatForm) {
    const chatInput = chatForm.querySelector("#message");
    const chatSubmitButton = chatForm.querySelector("button[type='submit']");
    let chatSubmitting = false;

    chatForm.addEventListener("submit", function (event) {
        if (chatSubmitting || !chatInput.value.trim()) {
            event.preventDefault();
            event.stopPropagation();
            return;
        }

        chatSubmitting = true;
    });

    chatInput.addEventListener("keydown", function (event) {
        if (
            event.key !== "Enter" ||
            event.shiftKey ||
            event.isComposing ||
            event.keyCode === 229
        ) {
            return;
        }

        event.preventDefault();

        if (chatSubmitting || !chatInput.value.trim()) {
            return;
        }

        chatForm.requestSubmit(chatSubmitButton);
    });
}
