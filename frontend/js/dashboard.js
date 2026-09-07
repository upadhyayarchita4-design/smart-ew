/* ============================================================
SMART EW SCAN STRATEGY
Main Dashboard Controller
Frontend <-> FastAPI Backend
============================================================ */

let dashboardState = {
health: null,
overview: null,
emitters: [],
threats: [],
nextScan: null,
performance: null
};

let dashboardRefreshTimer = null;

/* ============================================================
DOM HELPER
============================================================ */

function $(id) {
return document.getElementById(id);
}

/* ============================================================
SAFE TEXT UPDATE
============================================================ */

function setText(id, value, fallback = "—") {
    const element = document.getElementById(id);

    if (!element) {
        return;
    }

    if (value === null || value === undefined || value === "") {
        element.textContent = fallback;
    } else {
        element.textContent = String(value);
    }
}

/* ============================================================
NUMBER FORMATTING
============================================================ */

function formatNumber(value, decimals = 2) {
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

return number.toFixed(decimals);


}

function formatPRI(value) {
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

return `${number.toFixed(2)} µs`;


}

/* ============================================================
LOAD DASHBOARD DATA
============================================================ */

async function loadDashboardData() {
try {
const results = await Promise.allSettled([
getHealth(),
getOverview(),
getEmitters(),
getThreats(),
getNextScan(),
getPerformance()
]);


    dashboardState.health =
        results[0].status === "fulfilled"
            ? results[0].value
            : null;

    dashboardState.overview =
        results[1].status === "fulfilled"
            ? results[1].value
            : null;

    dashboardState.emitters =
        results[2].status === "fulfilled"
            ? normalizeArray(results[2].value, "emitters")
            : [];

    dashboardState.threats =
        results[3].status === "fulfilled"
            ? normalizeArray(results[3].value, "threats")
            : [];

    dashboardState.nextScan =
        results[4].status === "fulfilled"
            ? extractNextScan(results[4].value)
            : null;

    dashboardState.performance =
        results[5].status === "fulfilled"
            ? results[5].value
            : null;
    console.log(
    "PERFORMANCE DATA:",
    dashboardState.performance
    );        

    updateConnectionStatus();
    updateHomeDashboard();
    updateConfiguration();

} catch (error) {
    console.error(
        "Dashboard data update failed:",
        error
    );

    updateConnectionStatus(true);
}


}

/* ============================================================
NORMALIZE API ARRAYS
============================================================ */

function normalizeArray(data, propertyName) {
if (Array.isArray(data)) {
return data;
}


if (
    data &&
    Array.isArray(data[propertyName])
) {
    return data[propertyName];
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
EXTRACT NEXT SCAN
============================================================ */

function extractNextScan(data) {
if (!data) {
return null;
}


if (
    data.next_scan &&
    typeof data.next_scan === "object"
) {
    return data.next_scan;
}

if (
    typeof data === "object" &&
    !Array.isArray(data)
) {
    return data;
}

return null;


}

/* ============================================================
CONNECTION STATUS
============================================================ */

function updateConnectionStatus(forceOffline = false) {
const online =
!forceOffline &&
dashboardState.health !== null;


setText(
    "system-status",
    online ? "SYSTEM ONLINE" : "BACKEND OFFLINE"
);

setText(
    "api-status",
    online ? "ONLINE" : "OFFLINE"
);

const wrapper =
    document.querySelector(".system-status-wrapper");

if (wrapper) {
    wrapper.classList.toggle("online", online);
    wrapper.classList.toggle("offline", !online);
}


}

/* ============================================================
HOME DASHBOARD
============================================================ */

function updateHomeDashboard() {
const emitters = dashboardState.emitters;
const nextScan = dashboardState.nextScan;
const performance = dashboardState.performance;


updateActiveEmitters(emitters);
updateAIConfidence(emitters);
updateScanPriority(nextScan);
updateDetectionRate(performance);
updateSmartScanDecision(nextScan);
updateThreatOverview(emitters);
updateSpectrumActivity(emitters);


}

/* ============================================================
ACTIVE EMITTERS
============================================================ */

function updateActiveEmitters(emitters) {
const activeCount =
countActiveEmitters(emitters);


setText(
    "active-emitters",
    activeCount
);

setText(
    "active-description",
    `${emitters.length} discovered emitter${emitters.length === 1 ? "" : "s"}`
);


}


function countActiveEmitters(emitters) {
    return emitters.filter((emitter) => {

        const activityState =
            String(
                emitter.activity_state ?? ""
            )
            .trim()
            .toUpperCase();

        return activityState === "HIGH";
    }).length;
}

/* ============================================================
AI CONFIDENCE
============================================================ */

function updateAIConfidence(emitters) {
const confidence =
calculateAverageConfidence(emitters);


if (confidence === null) {
    setText(
        "ai-confidence",
        "—"
    );

    setText(
        "ai-description",
        "Confidence data unavailable"
    );

    return;
}

setText(
    "ai-confidence",
    `${formatNumber(confidence * 100, 1)}%`
);

setText(
    "ai-description",
    "Emitter state confidence"
);


}

function calculateAverageConfidence(emitters) {
const values = emitters
.map((emitter) =>
Number(emitter.state_confidence)
)
.filter((value) =>
Number.isFinite(value)
);


if (values.length === 0) {
    return null;
}

const average =
    values.reduce(
        (sum, value) => sum + value,
        0
    ) / values.length;

if (average > 1) {
    return average / 100;
}

return average;


}

/* ============================================================
SCAN PRIORITY
============================================================ */

function updateScanPriority(scan) {
if (!scan) {
setText(
"scan-priority-card",
"—"
);


    setText(
        "scan-priority-description",
        "Strategy unavailable"
    );

    return;
}

setText(
    "scan-priority-card",
    formatNumber(
        scan.priority_score,
        3
    )
);

setText(
    "scan-priority-description",
    scan.emitter_id !== undefined
        ? `Emitter ${scan.emitter_id} selected`
        : "Next scan selected"
);


}

/* ============================================================
AI IMPROVEMENT
============================================================ */

function updateDetectionRate(performance) {
    const valueElement = document.getElementById("detection-rate");
    const descriptionElement = document.getElementById("detection-description");

    if (!valueElement) {
        return;
    }

    // Read the exact field returned by /api/performance
    const improvement = Number(
        performance?.mae_improvement_percent
    );

    console.log(
        "AI IMPROVEMENT VALUE:",
        improvement
    );

    if (Number.isFinite(improvement)) {

        valueElement.textContent =
            `${improvement.toFixed(1)}%`;

        if (descriptionElement) {
            descriptionElement.textContent =
                "LSTM MAE improvement over baseline";
        }

        return;
    }

    valueElement.textContent = "—";

    if (descriptionElement) {
        descriptionElement.textContent =
            "Performance data unavailable";
    }
}
/* ============================================================
SMART SCAN DECISION
============================================================ */

function updateSmartScanDecision(scan) {
if (!scan) {
setText("scan-emitter", "—");
setText("scan-threat", "WAITING");
setText("scan-action", "Awaiting strategy");
setText("current-pri", "—");
setText("predicted-pri", "—");
setText("scan-priority", "—");
setText("scan-ai-status", "—");
setText("scan-interval", "—");
setText(
"strategy-message",
"Waiting for scan strategy..."
);


    return;
}

setText(
    "scan-emitter",
    scan.emitter_id
);

setText(
    "scan-threat",
    scan.threat_level,
    "UNKNOWN"
);

setText(
    "scan-action",
    scan.scan_action,
    "Awaiting action"
);

setText(
    "current-pri",
    formatPRI(scan.current_pri)
);

setText(
    "predicted-pri",
    formatPRI(scan.predicted_pri)
);

setText(
    "scan-priority",
    formatNumber(
        scan.priority_score,
        3
    )
);

setText(
    "scan-ai-status",
    scan.lstm_prediction_status,
    "UNKNOWN"
);

if (
    scan.recommended_scan_interval !== null &&
    scan.recommended_scan_interval !== undefined
) {
    setText(
        "scan-interval",
        `${formatNumber(scan.recommended_scan_interval, 2)} µs`
    );
} else {
    setText(
        "scan-interval",
        "—"
    );
}

const messageParts = [];

if (scan.scan_action) {
    messageParts.push(
        String(scan.scan_action)
    );
}

if (scan.scan_allocation !== null &&
    scan.scan_allocation !== undefined) {
    messageParts.push(
        `Allocation: ${formatNumber(
            scan.scan_allocation,
            4
        )}`
    );
}

if (scan.threat_level) {
    messageParts.push(
        `Threat: ${scan.threat_level}`
    );
}

setText(
    "strategy-message",
    messageParts.length > 0
        ? messageParts.join(" • ")
        : "Scan strategy available"
);

updateThreatBadge(
    $("scan-threat"),
    scan.threat_level
);


}

/* ============================================================
THREAT BADGE
============================================================ */

function updateThreatBadge(element, level) {
if (!element) {
return;
}


element.classList.remove(
    "high",
    "medium",
    "low"
);

const levelText =
    String(
        level ?? ""
    ).trim().toUpperCase();

if (levelText === "HIGH") {
    element.classList.add("high");
} else if (levelText === "MEDIUM") {
    element.classList.add("medium");
} else if (levelText === "LOW") {
    element.classList.add("low");
}


}

/* ============================================================
THREAT OVERVIEW
============================================================ */

function updateThreatOverview(emitters) {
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

setText(
    "high-count",
    high
);

setText(
    "medium-count",
    medium
);

setText(
    "low-count",
    low
);

setText(
    "threat-total",
    `${emitters.length} emitter${emitters.length === 1 ? "" : "s"}`
);


}

function countThreatLevel(emitters, level) {
return emitters.filter((emitter) => {
return (
String(
emitter.threat_level ?? ""
).trim().toUpperCase() === level
);
}).length;
}

/* ============================================================
SPECTRUM ACTIVITY
============================================================ */

function updateSpectrumActivity(emitters) {
const container =
$("activity-bars");


const empty =
    $("spectrum-empty");

if (!container) {
    return;
}

container.innerHTML = "";

if (emitters.length === 0) {
    if (empty) {
        empty.style.display = "block";
    }

    return;
}

if (empty) {
    empty.style.display = "none";
}

const pulseCounts =
    emitters
        .map((emitter) =>
            Number(emitter.pulse_count)
        )
        .filter((value) =>
            Number.isFinite(value) &&
            value >= 0
        );

const maximum =
    pulseCounts.length > 0
        ? Math.max(...pulseCounts)
        : 0;

emitters.forEach((emitter) => {
    const pulseCount =
        Number(emitter.pulse_count);

    const bar =
        document.createElement("div");

    bar.className =
        "activity-bar";

    let height = 8;

    if (
        Number.isFinite(pulseCount) &&
        maximum > 0
    ) {
        height =
            Math.max(
                8,
                (pulseCount / maximum) * 100
            );
    }

    bar.style.height =
        `${height}%`;

    const level =
        String(
            emitter.threat_level ?? ""
        ).trim().toLowerCase();

    if (
        level === "high" ||
        level === "medium" ||
        level === "low"
    ) {
        bar.classList.add(level);
    }

    bar.title =
        `Emitter ${emitter.emitter_id ?? "—"} | Pulses: ${
            Number.isFinite(pulseCount)
                ? pulseCount
                : "—"
        }`;

    container.appendChild(bar);
});


}

/* ============================================================
CONFIGURATION
============================================================ */

function updateConfiguration() {
const select =
$("configuration-select");


if (!select) {
    return;
}

if (select.options.length === 0) {
    const option =
        document.createElement("option");

    option.value = "auto";
    option.textContent = "AUTO";

    select.appendChild(option);
}


}

/* ============================================================
SYSTEM CLOCK
============================================================ */

function updateClock() {
const clock =
$("system-time");


if (!clock) {
    return;
}

const now =
    new Date();

clock.textContent =
    now.toLocaleTimeString(
        "en-IN",
        {
            hour12: false
        }
    );


}

/* ============================================================
NAVIGATION
============================================================ */

function setupNavigation() {
const links =
document.querySelectorAll(
".nav-link"
);


links.forEach((link) => {
    link.addEventListener(
        "click",
        () => {
            links.forEach((item) => {
                item.classList.remove("active");
            });

            link.classList.add("active");
        }
    );
});


}

/* ============================================================
INITIALIZATION
============================================================ */

document.addEventListener(
"DOMContentLoaded",
async function () {
console.log(
"SMART-EW Dashboard starting..."
);


    setupNavigation();

    updateClock();

    setInterval(
        updateClock,
        1000
    );

    await loadDashboardData();

    dashboardRefreshTimer =
        setInterval(
            loadDashboardData,
            5000
        );

    console.log(
        "SMART-EW Dashboard ready."
    );
}


);
