const filterForm = document.querySelector(".analytics-filters");
const charts = {};

const ACCENT = "#8b6fd6";
const PIE_COLOURS = ["#8b6fd6", "#b9a6ee", "#5a3fa8", "#d9cff7", "#3d2a73", "#a58be0", "#e9e3fb", "#6c4fc0", "#cbbdf3", "#2a1d50"];

function chartTextColour() {
    if (document.documentElement.getAttribute("data-bs-theme") === "dark") {
        return "#e2dbff";
    } else {
        return "#212529";
    }
}

function wrapLabel(text, maxLength) {
    // split a long title into lines without cutting words in half
    const words = text.split(" ");
    const lines = [];
    let currentLine = "";

    for (const word of words) {
        if (currentLine === "") {
            currentLine = word;
        } else if ((currentLine + " " + word).length <= maxLength) {
            currentLine = currentLine + " " + word;
        } else {
            lines.push(currentLine);
            currentLine = word;
        }
    }

    if (currentLine !== "") {
        lines.push(currentLine);
    }

    return lines;
}

function drawChart(name, type, labels, values, label) {
    // a canvas can only hold one chart, so remove the old one first
    if (charts[name] !== undefined) {
        charts[name].destroy();
    }

    let colours = ACCENT;
    if (type === "doughnut") {
        colours = PIE_COLOURS;
    }

    // aspectRatio = width / height, so 2 means twice as wide as tall
    const options = {
        responsive: true,
        aspectRatio: 2,
        plugins: {
            legend: { display: false },
        },
    };

    if (type === "doughnut") {
        // legend on the right keeps the doughnut small
        options.plugins.legend = { display: true, position: "right" };
    } else if (name === "best") {
        // horizontal bars so long book titles are readable
        options.indexAxis = "y";
        options.scales = {
            x: { beginAtZero: true, ticks: { precision: 0 } },
        };
    } else {
        // the daily line chart is full width, so make it flatter
        options.aspectRatio = 4;
        options.scales = {
            y: { beginAtZero: true },
        };
    }

    const canvas = document.querySelector(".chart-" + name);
    charts[name] = new Chart(canvas, {
        type: type,
        data: {
            labels: labels,
            datasets: [{
                label: label,
                data: values,
                backgroundColor: colours,
                borderColor: ACCENT,
            }],
        },
        options: options,
    });
}

function fillTable(name, rows, keys) {
    const body = document.querySelector("[data-table='" + name + "']");
    body.textContent = "";

    if (rows.length === 0) {
        const emptyRow = document.createElement("tr");
        const emptyCell = document.createElement("td");
        emptyCell.setAttribute("colspan", keys.length);
        emptyCell.textContent = "No data for these filters.";
        emptyRow.appendChild(emptyCell);
        body.appendChild(emptyRow);
        return;
    }

    for (const row of rows) {
        const tableRow = document.createElement("tr");
        for (const key of keys) {
            const cell = document.createElement("td");
            // textContent, never innerHTML
            //search terms are typed by users
            cell.textContent = row[key];
            tableRow.appendChild(cell);
        }
        body.appendChild(tableRow);
    }
}

function loadData() {
    const params = new URLSearchParams(new FormData(filterForm));
    const url = filterForm.dataset.url + "?" + params.toString();

    fetch(url)
        .then(function (response) {
            if (response.ok) {
                return response.json();
            } else {
                throw new Error("Could not load analytics (" + response.status + ")");
            }
        })
        .then(function (data) {
            Chart.defaults.color = chartTextColour();

            document.querySelector("[data-stat='revenue']").textContent = "€" + data.totals.revenue.toFixed(2);
            document.querySelector("[data-stat='orders']").textContent = data.totals.orders;
            document.querySelector("[data-stat='units']").textContent = data.totals.units;
            document.querySelector("[data-stat='rating']").textContent = data.totals.average_rating + " ★";

            drawChart("daily", "line", data.daily.labels, data.daily.values, "Revenue (€)");
            const bestLabels = [];
            for (const title of data.best_sellers.labels) {
                bestLabels.push(wrapLabel(title, 20));
            }
            drawChart("best", "bar", bestLabels, data.best_sellers.values, "Units sold");
            drawChart("categories", "doughnut", data.categories.labels, data.categories.values, "Revenue (€)");

            fillTable("rated", data.top_rated, ["title", "average", "count"]);
            fillTable("searches", data.top_searches, ["term", "times"]);
        })
        .catch(function (error) {
            console.error(error);
        });
}

// any filter change reloads the data without reloading the page
filterForm.addEventListener("change", loadData);

// pressing enter in a date box shouldnt reload the page
filterForm.addEventListener("submit", function (event) {
    event.preventDefault();
    loadData();
});

// redraw after the dark mode toggle so the chart text colour matches
const themeToggle = document.querySelector("#theme-toggle");
if (themeToggle !== null) {
    themeToggle.addEventListener("click", loadData);
}

loadData();