// My Library saves reading progress with fetch() and updates the card without reloading

// Set each progress bar's starting width from its data-percent value
const progressBars = document.querySelectorAll(".progress-bar[data-percent]");

progressBars.forEach(function (bar) {
    bar.style.width = bar.getAttribute("data-percent") + "%";
});

const progressForms = document.querySelectorAll(".progress-form");

progressForms.forEach(function (form) {
    form.addEventListener("submit", function (event) {
        // stop the normal form submission (which would reload the page)
        event.preventDefault();

        const card = form.closest(".card-body");
        const progressBox = card.querySelector(".progress");
        const progressBar = card.querySelector(".progress-bar");
        const pagesReadText = card.querySelector(".pages-read-text");
        const percentText = card.querySelector(".percent-text");
        const finishText = card.querySelector(".finish-text");
        const finishedBadge = card.querySelector(".finished-badge");

        const url = form.getAttribute("action");
        const formData = new FormData(form);
        const csrfToken = form.querySelector("[name=csrfmiddlewaretoken]").value;

        fetch(url, {
            method: "POST",
            headers: { "X-CSRFToken": csrfToken },
            body: formData,
        })
            .then(function (response) {
                return response.json();
            })
            .then(function (data) {
                if (data.error !== undefined) {
                    finishText.textContent = data.error;
                    finishText.classList.add("text-danger");
                } else {
                    finishText.classList.remove("text-danger");

                    progressBar.style.width = data.percent + "%";
                    progressBox.setAttribute("aria-valuenow", data.percent);
                    pagesReadText.textContent = data.pages_read;
                    percentText.textContent = data.percent;

                    if (data.finished === true) {
                        finishText.textContent = "You finished this book. Well done!";
                        finishedBadge.classList.remove("d-none");
                    } else {
                        finishText.textContent = "Estimated finish: " + data.finish_date;
                        finishedBadge.classList.add("d-none");
                    }
                }
            })
            .catch(function () {
                finishText.textContent = "Something went wrong. Please try again.";
                finishText.classList.add("text-danger");
            });
    });
});