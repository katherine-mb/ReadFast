// Dark mode
// pick the starting theme: the user's saved choice, otherwise their computer's setting
const savedTheme = localStorage.getItem("readfast-theme");
let currentTheme = "light";

if (savedTheme !== null) {
    currentTheme = savedTheme;
} else {
    if (window.matchMedia("(prefers-color-scheme: dark)").matches) {
        currentTheme = "dark";
    }
}

// apply it straight away, before the page is drawn, so it doesn't flash white first
document.documentElement.setAttribute("data-bs-theme", currentTheme);

// shows a sun in dark mode (click for light) and a moon in light mode (click for dark)
function updateToggleIcon(theme) {
    const icon = document.querySelector("#theme-toggle-icon");
    if (icon !== null) {
        if (theme === "dark") {
            icon.classList.remove("bi-moon-stars");
            icon.classList.add("bi-sun");
        } else {
            icon.classList.remove("bi-sun");
            icon.classList.add("bi-moon-stars");
        }
    }
}

// once the page has loaded, connect the navbar button
document.addEventListener("DOMContentLoaded", function () {
    const toggleButton = document.querySelector("#theme-toggle");
    updateToggleIcon(currentTheme);

    if (toggleButton !== null) {
        toggleButton.addEventListener("click", function () {
            if (currentTheme === "dark") {
                currentTheme = "light";
            } else {
                currentTheme = "dark";
            }
            document.documentElement.setAttribute("data-bs-theme", currentTheme);
            localStorage.setItem("readfast-theme", currentTheme);
            updateToggleIcon(currentTheme);
        });
    }
});