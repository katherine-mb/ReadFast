// star ratings: sends the chosen rating with fetch() and updates the page without reloading

const ratingBox = document.querySelector("#rating-box");

// fills in the first "count" stars and empties the rest
function showStars(stars, count) {
    stars.forEach(function (star) {
        const icon = star.querySelector("i");
        const starNumber = Number(star.getAttribute("data-stars"));
        if (starNumber <= count) {
            icon.classList.remove("bi-star");
            icon.classList.add("bi-star-fill");
        } else {
            icon.classList.remove("bi-star-fill");
            icon.classList.add("bi-star");
        }
    });
}

// the rating box only exists for logged in users
if (ratingBox !== null) {
    const stars = ratingBox.querySelectorAll(".rating-star");
    const url = ratingBox.getAttribute("data-url");
    const csrfToken = ratingBox.querySelector("[name=csrfmiddlewaretoken]").value;
    const message = ratingBox.querySelector(".rating-message");
    const averageText = document.querySelector(".rating-average");
    const countText = document.querySelector(".rating-count");

    stars.forEach(function (star) {
        star.addEventListener("click", function () {
            const chosenStars = star.getAttribute("data-stars");

            const formData = new FormData();
            formData.append("stars", chosenStars);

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
                        message.textContent = data.error;
                        message.classList.remove("text-success");
                        message.classList.add("text-danger");
                    } else {
                        showStars(stars, data.user_rating);
                        averageText.textContent = data.average;
                        if (data.count === 1) {
                            countText.textContent = "(1 rating)";
                        } else {
                            countText.textContent = "(" + data.count + " ratings)";
                        }
                        message.textContent = "Thanks! You rated this " + data.user_rating + " out of 5.";
                        message.classList.remove("text-danger");
                        message.classList.add("text-success");
                    }
                })
                .catch(function () {
                    message.textContent = "Something went wrong. Please try again.";
                    message.classList.remove("text-success");
                    message.classList.add("text-danger");
                });
        });
    });
}