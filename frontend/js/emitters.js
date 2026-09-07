/* ============================================================
   SMART EW SCAN STRATEGY
   EMITTER TRACKING PAGE
   Frontend <-> FastAPI Backend
   ============================================================ */

let emitterPageState = {
    emitters: []
};


/* ============================================================
   DOM HELPER
   ============================================================ */

function emitterElement(id) {
    return document.getElementById(id);
}


/* ============================================================
   TEXT HELPER
   ============================================================ */

function setEmitterText(id, value, fallback = "—") {

    const element = emitterElement(id);

    if (!element) {
        return;
    }

    if (
        value === null ||
        value === undefined ||
        value === ""
    ) {
        element.textContent = fallback;
        return;
    }

    element.textContent = String(value);
}


/* ============================================================
   NUMBER FORMAT
   ============================================================ */

function formatEmitterNumber(value, decimals = 2) {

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


/* ============================================================
   PRI FORMAT
   ============================================================ */

function formatEmitterPRI(value) {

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
   CONFIDENCE FORMAT
   ============================================================ */

function formatEmitterConfidence(value) {

    if (
        value === null ||
        value === undefined ||
        value === ""
    ) {
        return "—";
    }

    let number = Number(value);

    if (!Number.isFinite(number)) {
        return "—";
    }

    if (number <= 1) {
        number *= 100;
    }

    return `${number.toFixed(1)}%`;
}


/* ============================================================
   NORMALIZE API RESPONSE
   ============================================================ */

function normalizeEmitterResponse(data) {

    if (Array.isArray(data)) {
        return data;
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
   LOAD EMITTER DATA
   ============================================================ */

async function loadEmitterPage() {

    try {

        const data = await getEmitters();

        emitterPageState.emitters =
            normalizeEmitterResponse(data);

        updateEmitterConnection(true);

        updateEmitterSummary(
            emitterPageState.emitters
        );

        renderEmitterTable(
            emitterPageState.emitters
        );

        setEmitterText(
            "tracking-message",
            `${emitterPageState.emitters.length} emitter${
                emitterPageState.emitters.length === 1
                    ? ""
                    : "s"
            } discovered and loaded successfully.`
        );

    } catch (error) {

        console.error(
            "Emitter tracking data failed:",
            error
        );

        emitterPageState.emitters = [];

        updateEmitterConnection(false);

        updateEmitterSummary([]);

        renderEmitterTable([]);

        setEmitterText(
            "tracking-message",
            "Emitter data unavailable. Check backend connection."
        );
    }
}


/* ============================================================
   CONNECTION STATUS
   ============================================================ */

function updateEmitterConnection(online) {

    setEmitterText(
        "system-status",
        online
            ? "SYSTEM ONLINE"
            : "BACKEND OFFLINE"
    );

    setEmitterText(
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
   SUMMARY
   ============================================================ */

function updateEmitterSummary(emitters) {

    const total = emitters.length;

    const highThreat =
        emitters.filter((emitter) => {

            return String(
                emitter.threat_level ?? ""
            )
            .trim()
            .toUpperCase() === "HIGH";

        }).length;


    const active =
        emitters.filter((emitter) => {

            return String(
                emitter.activity_state ?? ""
            )
            .trim()
            .toUpperCase() === "HIGH";

        }).length;


    const sorted =
        [...emitters]
        .filter((emitter) => {

            const value =
                Number(emitter.priority_score);

            return Number.isFinite(value);

        })
        .sort((a, b) => {

            return (
                Number(b.priority_score) -
                Number(a.priority_score)
            );

        });


    const topEmitter =
        sorted.length > 0
            ? sorted[0]
            : null;


    setEmitterText(
        "emitter-total",
        total
    );

    setEmitterText(
        "emitter-total-description",
        `${total} discovered emitter${
            total === 1 ? "" : "s"
        }`
    );


    setEmitterText(
        "high-threat-count",
        highThreat
    );


    setEmitterText(
        "active-emitter-count",
        active
    );


    if (topEmitter) {

        setEmitterText(
            "top-priority-emitter",
            topEmitter.emitter_id
        );

        setEmitterText(
            "top-priority-description",
            `Priority ${formatEmitterNumber(
                topEmitter.priority_score,
                3
            )}`
        );

    } else {

        setEmitterText(
            "top-priority-emitter",
            "—"
        );

        setEmitterText(
            "top-priority-description",
            "Priority data unavailable"
        );
    }
}


/* ============================================================
   THREAT CLASS
   ============================================================ */

function getThreatClass(level) {

    const value =
        String(level ?? "")
        .trim()
        .toLowerCase();

    if (
        value === "high" ||
        value === "medium" ||
        value === "low"
    ) {
        return value;
    }

    return "";
}


/* ============================================================
   AI STATUS CLASS
   ============================================================ */

function getAIStatusClass(status) {

    const value =
        String(status ?? "")
        .trim()
        .toLowerCase();

    if (
        value.includes("lstm")
    ) {
        return "ai-active";
    }

    if (
        value.includes("fallback")
    ) {
        return "ai-fallback";
    }

    return "";
}


/* ============================================================
   RENDER EMITTER TABLE
   ============================================================ */

function renderEmitterTable(emitters) {

    const tableBody =
        emitterElement(
            "emitters-table-body"
        );

    if (!tableBody) {
        return;
    }

    tableBody.innerHTML = "";


    if (emitters.length === 0) {

        const row =
            document.createElement("tr");

        const cell =
            document.createElement("td");

        cell.colSpan = 10;

        cell.className =
            "table-empty";

        cell.textContent =
            "Emitter data unavailable.";

        row.appendChild(cell);

        tableBody.appendChild(row);

        return;
    }


    const sortedEmitters =
        [...emitters].sort((a, b) => {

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

            if (Number.isFinite(orderA)) {
                return -1;
            }

            if (Number.isFinite(orderB)) {
                return 1;
            }

            return 0;
        });


    sortedEmitters.forEach((emitter) => {

        const row =
            document.createElement("tr");


        const emitterCell =
            document.createElement("td");

        emitterCell.textContent =
            emitter.emitter_id ?? "—";

        row.appendChild(emitterCell);


        const threatCell =
            document.createElement("td");

        const threatBadge =
            document.createElement("span");

        threatBadge.className =
            `threat-badge ${
                getThreatClass(
                    emitter.threat_level
                )
            }`;

        threatBadge.textContent =
            emitter.threat_level ?? "—";

        threatCell.appendChild(
            threatBadge
        );

        row.appendChild(threatCell);


        const activityCell =
            document.createElement("td");

        activityCell.textContent =
            emitter.activity_state ?? "—";

        row.appendChild(activityCell);


        const currentPRI =
            document.createElement("td");

        currentPRI.textContent =
            formatEmitterPRI(
                emitter.current_pri
            );

        row.appendChild(currentPRI);


        const predictedPRI =
            document.createElement("td");

        predictedPRI.textContent =
            formatEmitterPRI(
                emitter.predicted_pri
            );

        row.appendChild(predictedPRI);


        const confidenceCell =
            document.createElement("td");

        confidenceCell.textContent =
            formatEmitterConfidence(
                emitter.state_confidence
            );

        row.appendChild(
            confidenceCell
        );


        const threatScoreCell =
            document.createElement("td");

        threatScoreCell.textContent =
            formatEmitterNumber(
                emitter.threat_score,
                3
            );

        row.appendChild(
            threatScoreCell
        );


        const priorityCell =
            document.createElement("td");

        priorityCell.textContent =
            formatEmitterNumber(
                emitter.priority_score,
                3
            );

        row.appendChild(
            priorityCell
        );


        const scanOrderCell =
            document.createElement("td");

        scanOrderCell.textContent =
            emitter.scan_order ?? "—";

        row.appendChild(
            scanOrderCell
        );


        const aiCell =
            document.createElement("td");

        const aiBadge =
            document.createElement("span");

        aiBadge.className =
            `ai-status ${
                getAIStatusClass(
                    emitter.lstm_prediction_status
                )
            }`;

        aiBadge.textContent =
            emitter.lstm_prediction_status ?? "—";

        aiCell.appendChild(
            aiBadge
        );

        row.appendChild(aiCell);


        tableBody.appendChild(row);
    });
}


/* ============================================================
   SYSTEM CLOCK
   ============================================================ */

function updateEmitterClock() {

    const clock =
        emitterElement(
            "system-time"
        );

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
   CONFIGURATION
   ============================================================ */

function updateEmitterConfiguration() {

    const select =
        emitterElement(
            "configuration-select"
        );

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

    select.value = "auto";
}


/* ============================================================
   AUTO REFRESH
   ============================================================ */

let emitterRefreshTimer = null;

function startEmitterRefresh() {

    if (emitterRefreshTimer) {

        clearInterval(
            emitterRefreshTimer
        );
    }

    emitterRefreshTimer =
        setInterval(
            loadEmitterPage,
            10000
        );
}


/* ============================================================
   PAGE INITIALIZATION
   ============================================================ */

document.addEventListener(
    "DOMContentLoaded",
    () => {

        updateEmitterClock();

        setInterval(
            updateEmitterClock,
            1000
        );

        updateEmitterConfiguration();

        loadEmitterPage();

        startEmitterRefresh();
    }
);