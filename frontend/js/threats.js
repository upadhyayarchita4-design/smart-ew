/* ============================================================
SMART EW SCAN STRATEGY
Threat Assessment Controller
Frontend <-> FastAPI Backend
============================================================ */

let threatPageState = {
threats: [],
emitters: [],
lastUpdate: null
};

let threatRefreshTimer = null;

/* ============================================================
BASIC HELPERS
============================================================ */

function threatElement(id) {
return document.getElementById(id);
}

function setThreatText(id, value, fallback) {


const element = threatElement(id);

if (!element) {
    return;
}

if (
    value === null ||
    value === undefined ||
    value === ""
) {
    element.textContent =
        fallback !== undefined ? fallback : "—";

    return;
}

element.textContent = String(value);


}

function formatThreatNumber(value, decimals) {


if (
    value === null ||
    value === undefined ||
    value === ""
) {
    return "—";
}

const number = Number(value);

if (!Number.isFinite(number)) {
    return "—";
}

return number.toFixed(
    decimals !== undefined ? decimals : 2
);


}

function formatThreatPRI(value) {


if (
    value === null ||
    value === undefined ||
    value === ""
) {
    return "—";
}

const number = Number(value);

if (!Number.isFinite(number)) {
    return "—";
}

return number.toFixed(2) + " µs";


}

/* ============================================================
RESPONSE NORMALIZATION
============================================================ */

function normalizeThreatArray(data) {


if (Array.isArray(data)) {
    return data;
}

if (
    data &&
    Array.isArray(data.threats)
) {
    return data.threats;
}

if (
    data &&
    Array.isArray(data.emitters)
) {
    return data.emitters;
}

if (
    data &&
    Array.isArray(data.data)
) {
    return data.data;
}

return [];


}

/* ============================================================
LOAD THREAT DATA
============================================================ */

async function loadThreatData() {


try {

    const results =
        await Promise.allSettled([
            getThreats(),
            getEmitters(),
            getHealth()
        ]);


    const threatResult = results[0];

    const emitterResult = results[1];

    const healthResult = results[2];


    if (
        threatResult.status === "fulfilled"
    ) {

        threatPageState.threats =
            normalizeThreatArray(
                threatResult.value
            );

    } else {

        threatPageState.threats = [];

    }


    if (
        emitterResult.status === "fulfilled"
    ) {

        threatPageState.emitters =
            normalizeThreatArray(
                emitterResult.value
            );

    } else {

        threatPageState.emitters = [];

    }


    threatPageState.lastUpdate =
        new Date();


    const backendOnline =
        healthResult.status === "fulfilled";


    updateThreatConnection(
        backendOnline
    );

    updateThreatSummary();

    updateThreatDistribution();

    updateThreatTable();

    updateThreatStatus();


} catch (error) {

    console.error(
        "Threat assessment update failed:",
        error
    );

    updateThreatConnection(false);

    setThreatText(
        "threat-system-message",
        "Unable to load threat assessment data."
    );

}


}

/* ============================================================
CONNECTION STATUS
============================================================ */

function updateThreatConnection(online) {


setThreatText(
    "system-status",
    online
        ? "SYSTEM ONLINE"
        : "BACKEND OFFLINE"
);

setThreatText(
    "api-status",
    online
        ? "ONLINE"
        : "OFFLINE"
);


const wrapper =
    document.querySelector(
        ".system-status-wrapper"
    );


if (wrapper) {

    wrapper.classList.toggle(
        "online",
        online
    );

    wrapper.classList.toggle(
        "offline",
        !online
    );

}


}

/* ============================================================
SUMMARY CARDS
============================================================ */

function updateThreatSummary() {


const emitters =
    getThreatSourceData();


const total =
    emitters.length;


const high =
    countThreatLevel(
        emitters,
        "HIGH"
    );


const medium =
    countThreatLevel(
        emitters,
        "MEDIUM"
    );


const low =
    countThreatLevel(
        emitters,
        "LOW"
    );


setThreatText(
    "total-threat-emitters",
    total
);


setThreatText(
    "total-threat-description",
    total === 1
        ? "1 emitter under assessment"
        : total + " emitters under assessment"
);


setThreatText(
    "high-threat-count",
    high
);


setThreatText(
    "high-threat-description",
    "Priority threat emitters"
);


setThreatText(
    "medium-threat-count",
    medium
);


setThreatText(
    "medium-threat-description",
    "Moderate threat emitters"
);


setThreatText(
    "low-threat-count",
    low
);


setThreatText(
    "low-threat-description",
    "Lower threat emitters"
);


}

/* ============================================================
THREAT SOURCE
============================================================ */

function getThreatSourceData() {


if (
    threatPageState.threats.length > 0
) {
    return threatPageState.threats;
}

return threatPageState.emitters;


}

/* ============================================================
THREAT COUNTS
============================================================ */

function countThreatLevel(
emitters,
level
) {


return emitters.filter(
    function (emitter) {

        const threat =
            String(
                emitter.threat_level || ""
            )
            .trim()
            .toUpperCase();

        return threat === level;

    }
).length;


}

/* ============================================================
THREAT DISTRIBUTION
============================================================ */

function updateThreatDistribution() {


const emitters =
    getThreatSourceData();


const high =
    countThreatLevel(
        emitters,
        "HIGH"
    );


const medium =
    countThreatLevel(
        emitters,
        "MEDIUM"
    );


const low =
    countThreatLevel(
        emitters,
        "LOW"
    );


setThreatText(
    "distribution-high",
    high
);


setThreatText(
    "distribution-medium",
    medium
);


setThreatText(
    "distribution-low",
    low
);


setThreatText(
    "threat-data-status",
    emitters.length > 0
        ? "LIVE DATA"
        : "DATA UNAVAILABLE"
);


}

/* ============================================================
THREAT TABLE
============================================================ */

function updateThreatTable() {


const tableBody =
    threatElement(
        "threat-table-body"
    );


if (!tableBody) {
    return;
}


const emitters =
    getThreatSourceData();


tableBody.innerHTML = "";


if (emitters.length === 0) {

    const row =
        document.createElement("tr");


    const cell =
        document.createElement("td");


    cell.colSpan = 10;

    cell.textContent =
        "Threat intelligence unavailable.";


    row.appendChild(cell);

    tableBody.appendChild(row);


    setThreatText(
        "threat-table-count",
        "0 emitters"
    );

    return;
}


const sortedEmitters =
    emitters.slice().sort(
        function (a, b) {

            const orderA =
                Number(a.scan_order);

            const orderB =
                Number(b.scan_order);


            if (
                Number.isFinite(orderA) &&
                Number.isFinite(orderB)
            ) {
                return orderA - orderB;
            }


            if (
                Number.isFinite(orderA)
            ) {
                return -1;
            }


            if (
                Number.isFinite(orderB)
            ) {
                return 1;
            }


            const scoreA =
                Number(a.priority_score);

            const scoreB =
                Number(b.priority_score);


            if (
                Number.isFinite(scoreA) &&
                Number.isFinite(scoreB)
            ) {
                return scoreB - scoreA;
            }


            return 0;

        }
    );


sortedEmitters.forEach(
    function (emitter) {

        const row =
            document.createElement("tr");


        addThreatCell(
            row,
            emitter.emitter_id
        );


        const threatCell =
            createThreatCell(
                emitter.threat_level
            );

        row.appendChild(
            threatCell
        );


        addThreatCell(
            row,
            formatThreatNumber(
                emitter.threat_score,
                3
            )
        );


        addThreatCell(
            row,
            emitter.activity_state
        );


        addThreatCell(
            row,
            formatThreatPRI(
                emitter.current_pri
            )
        );


        addThreatCell(
            row,
            formatThreatPRI(
                emitter.predicted_pri
            )
        );


        addThreatCell(
            row,
            formatThreatNumber(
                emitter.priority_score,
                3
            )
        );


        addThreatCell(
            row,
            emitter.scan_order
        );


        addThreatCell(
            row,
            emitter.scan_action
        );


        const aiCell =
            createAIStatusCell(
                emitter.lstm_prediction_status
            );


        row.appendChild(
            aiCell
        );


        tableBody.appendChild(
            row
        );

    }
);


setThreatText(
    "threat-table-count",
    sortedEmitters.length +
        (
            sortedEmitters.length === 1
                ? " emitter"
                : " emitters"
        )
);


}

/* ============================================================
TABLE CELL
============================================================ */

function addThreatCell(
row,
value
) {


const cell =
    document.createElement("td");


if (
    value === null ||
    value === undefined ||
    value === ""
) {

    cell.textContent = "—";

} else {

    cell.textContent =
        String(value);

}


row.appendChild(cell);


}

/* ============================================================
THREAT CELL
============================================================ */

function createThreatCell(level) {


const cell =
    document.createElement("td");


const badge =
    document.createElement("span");


const normalized =
    String(level || "")
    .trim()
    .toUpperCase();


badge.className =
    "threat-badge";


if (
    normalized === "HIGH"
) {

    badge.classList.add("high");

} else if (
    normalized === "MEDIUM"
) {

    badge.classList.add("medium");

} else if (
    normalized === "LOW"
) {

    badge.classList.add("low");

}


badge.textContent =
    normalized || "UNKNOWN";


cell.appendChild(badge);


return cell;


}

/* ============================================================
AI STATUS CELL
============================================================ */

function createAIStatusCell(status) {


const cell =
    document.createElement("td");


const badge =
    document.createElement("span");


const normalized =
    String(status || "")
    .trim();


badge.className =
    "ai-status";


if (
    normalized.toLowerCase()
    .indexOf("lstm") !== -1
) {

    badge.classList.add("lstm");

} else if (
    normalized.toLowerCase()
    .indexOf("fallback") !== -1
) {

    badge.classList.add("fallback");

}


badge.textContent =
    normalized || "—";


cell.appendChild(badge);


return cell;


}

/* ============================================================
STATUS PANEL
============================================================ */

function updateThreatStatus() {


const emitters =
    getThreatSourceData();


if (emitters.length === 0) {

    setThreatText(
        "threat-source",
        "Backend threat data unavailable."
    );


    setThreatText(
        "threat-system-message",
        "No threat records are currently available."
    );


    return;
}


setThreatText(
    "threat-source",
    "FastAPI backend threat assessment data"
);


if (
    threatPageState.lastUpdate
) {

    setThreatText(
        "threat-last-update",
        threatPageState.lastUpdate
            .toLocaleTimeString()
    );

}


setThreatText(
    "threat-system-message",
    emitters.length +
        " emitter" +
        (
            emitters.length === 1
                ? ""
                : "s"
        ) +
        " currently available for threat assessment."
);


}

/* ============================================================
SYSTEM CLOCK
============================================================ */

function updateThreatClock() {


const clock =
    threatElement(
        "system-time"
    );


if (!clock) {
    return;
}


const now =
    new Date();


clock.textContent =
    now.toLocaleTimeString();


}

/* ============================================================
CONFIGURATION
============================================================ */

function initializeThreatConfiguration() {


const select =
    threatElement(
        "configuration-select"
    );


if (!select) {
    return;
}


if (
    select.options.length === 0
) {

    const option =
        document.createElement(
            "option"
        );


    option.value = "auto";

    option.textContent = "AUTO";

    select.appendChild(
        option
    );

}


select.value = "auto";


}

/* ============================================================
NAVIGATION
============================================================ */

function initializeThreatNavigation() {


const links =
    document.querySelectorAll(
        ".nav-link"
    );


links.forEach(
    function (link) {

        const currentPage =
            link.getAttribute(
                "href"
            );


        if (
            currentPage ===
            "threats.html"
        ) {

            link.classList.add(
                "active"
            );

        } else {

            link.classList.remove(
                "active"
            );

        }

    }
);

}

/* ============================================================
INITIALIZATION
============================================================ */

document.addEventListener(
"DOMContentLoaded",
function () {


    initializeThreatConfiguration();

    initializeThreatNavigation();

    updateThreatClock();


    setInterval(
        updateThreatClock,
        1000
    );


    loadThreatData();


    threatRefreshTimer =
        setInterval(
            loadThreatData,
            10000
        );

}


);
