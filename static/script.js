function copyText(text) {
    navigator.clipboard.writeText(text)
        .then(function () {
            alert("Copied!");
        })
        .catch(function () {
            alert("Could not copy text.");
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