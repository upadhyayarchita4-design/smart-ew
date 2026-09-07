const state = {
nextScan: null,
strategy: [],
lastUpdate: null
};

/* =====================================================
BASIC HELPERS
===================================================== */

function getElement(id) {
return document.getElementById(id);
}

function safeNumber(value, fallback) {
const number = Number(value);


if (Number.isFinite(number)) {
    return number;
}

return fallback;


}

function formatNumber(value, decimals) {
const number = Number(value);


if (!Number.isFinite(number)) {
    return "—";
}

return number.toFixed(decimals);


}

function formatPri(value) {
const number = Number(value);


if (!Number.isFinite(number)) {
    return "—";
}

return number.toFixed(2) + " µs";


}

function formatPercent(value) {
const number = Number(value);

if (!Number.isFinite(number)) {
    return "—";
}

return number.toFixed(1) + "%";


}

function normalizeArray(data) {


if (Array.isArray(data)) {
    return data;
}

if (!data || typeof data !== "object") {
    return [];
}

if (Array.isArray(data.strategy)) {
    return data.strategy;
}

if (Array.isArray(data.scan_strategy)) {
    return data.scan_strategy;
}

if (Array.isArray(data.emitters)) {
    return data.emitters;
}

if (Array.isArray(data.data)) {
    return data.data;
}

return [];

}

function getNextScanRecord(data) {


if (!data || typeof data !== "object") {
    return null;
}

if (data.next_scan && typeof data.next_scan === "object") {
    return data.next_scan;
}

if (data.recommended_scan && typeof data.recommended_scan === "object") {
    return data.recommended_scan;
}

if (data.data && typeof data.data === "object" && !Array.isArray(data.data)) {
    return data.data;
}

if (data.emitter_id !== undefined && data.emitter_id !== null) {
    return data;
}

return null;


}

function getEmitterKey(record) {


if (!record || typeof record !== "object") {
    return null;
}

if (record.emitter_id !== undefined && record.emitter_id !== null) {
    return String(record.emitter_id);
}

if (record.id !== undefined && record.id !== null) {
    return String(record.id);
}

return null;


}

function mergeScanData(strategyRecords, nextRecord) {


if (!Array.isArray(strategyRecords)) {
    return [];
}

if (!nextRecord) {
    return strategyRecords.slice();
}

const nextKey = getEmitterKey(nextRecord);

if (nextKey === null) {
    return strategyRecords.slice();
}

return strategyRecords.map(function(record) {

    const recordKey = getEmitterKey(record);

    if (recordKey !== nextKey) {
        return record;
    }

    return Object.assign({}, record, {
        scan_order: nextRecord.scan_order,
        scan_allocation: nextRecord.scan_allocation,
        scan_action: nextRecord.scan_action,
        recommended_scan_interval: nextRecord.recommended_scan_interval
    });
});


}

/* =====================================================
CONNECTION STATUS
===================================================== */

function updateConnectionStatus(connected) {


const statusElements =
    document.querySelectorAll(".status-dot, .connection-status");

statusElements.forEach(function(element) {

    if (connected) {
        element.classList.remove("offline");
        element.classList.add("online");
    } else {
        element.classList.remove("online");
        element.classList.add("offline");
    }
});


}

/* =====================================================
SUMMARY CARDS
===================================================== */

function updateSummary() {


const record = state.nextScan;

if (!record) {
    return;
}

const emitterElement = getElement("next-emitter");
const priorityElement = getElement("next-priority");
const threatElement = getElement("next-threat");
const orderElement = getElement("next-scan-order");

if (emitterElement) {
    emitterElement.textContent =
        record.emitter_id !== undefined
            ? String(record.emitter_id)
            : "—";
}

if (priorityElement) {
    priorityElement.textContent =
        formatNumber(record.priority_score, 3);
}

if (threatElement) {
    threatElement.textContent =
        record.threat_level || "—";
}

if (orderElement) {
    orderElement.textContent =
        record.scan_order !== undefined
            ? String(record.scan_order)
            : "—";
}

const emitterDescription =
    getElement("next-emitter-description");

const priorityDescription =
    getElement("next-priority-description");

const threatDescription =
    getElement("next-threat-description");

const orderDescription =
    getElement("next-scan-order-description");

if (emitterDescription) {
    emitterDescription.textContent =
        "AI recommended emitter";
}

if (priorityDescription) {
    priorityDescription.textContent =
        "Highest current scan priority";
}

if (threatDescription) {
    threatDescription.textContent =
        "Recommended emitter threat level";
}

if (orderDescription) {
    orderDescription.textContent =
        "Recommended scan sequence";
}


}

/* =====================================================
THREAT BADGE
===================================================== */

function createThreatBadge(level) {


const badge = document.createElement("span");

badge.className = "threat-badge";

const normalized =
    String(level || "UNKNOWN").toUpperCase();

badge.textContent = normalized;

if (normalized === "HIGH") {
    badge.classList.add("high");
} else if (normalized === "MEDIUM") {
    badge.classList.add("medium");
} else if (normalized === "LOW") {
    badge.classList.add("low");
} else {
    badge.classList.add("unknown");
}

return badge;


}

/* =====================================================
AI STATUS BADGE
===================================================== */

function createAIStatusBadge(status) {

const badge = document.createElement("span");

badge.className = "ai-status-badge";

if (status) {
    badge.textContent = String(status);
} else {
    badge.textContent = "—";
}

return badge;


}

/* =====================================================
AI DECISION PANEL
===================================================== */

function updateAIDecision() {


const record = state.nextScan;

if (!record) {
    return;
}

const emitterElement =
    getElement("recommended-emitter");

const threatElement =
    getElement("scan-threat-badge");

const actionElement =
    getElement("scan-action");

const currentPriElement =
    getElement("current-pri");

const predictedPriElement =
    getElement("predicted-pri");

const priorityElement =
    getElement("priority-score");

const urgencyElement =
    getElement("scan-urgency");

const dwellElement =
    getElement("dwell-weight");

const allocationElement =
    getElement("scan-allocation");

const intervalElement =
    getElement("scan-interval");

const aiStatusElement =
    getElement("scan-ai-status");

const strategyMessageElement =
    getElement("strategy-message");

if (emitterElement) {
    emitterElement.textContent =
        record.emitter_id !== undefined
            ? String(record.emitter_id)
            : "—";
}

if (threatElement) {

    threatElement.innerHTML = "";

    threatElement.appendChild(
        createThreatBadge(record.threat_level)
    );
}

if (actionElement) {
    actionElement.textContent =
        record.scan_action || "—";
}

if (currentPriElement) {
    currentPriElement.textContent =
        formatPri(record.current_pri);
}

if (predictedPriElement) {
    predictedPriElement.textContent =
        formatPri(record.predicted_pri);
}

if (priorityElement) {
    priorityElement.textContent =
        formatNumber(record.priority_score, 3);
}

if (urgencyElement) {
    urgencyElement.textContent =
        formatNumber(record.scan_urgency, 4);
}

if (dwellElement) {
    dwellElement.textContent =
        formatNumber(record.dwell_weight, 4);
}

if (allocationElement) {
    allocationElement.textContent =
        formatNumber(record.scan_allocation, 4);
}

if (intervalElement) {
    intervalElement.textContent =
        formatPri(record.recommended_scan_interval);
}

if (aiStatusElement) {

    aiStatusElement.innerHTML = "";

    aiStatusElement.appendChild(
        createAIStatusBadge(
            record.lstm_prediction_status
        )
    );
}

if (strategyMessageElement) {

    const action =
        record.scan_action || "SCAN";

    const urgency =
        formatNumber(record.scan_urgency, 4);

    const allocation =
        formatNumber(record.scan_allocation, 4);

    const threat =
        record.threat_level || "—";

    strategyMessageElement.textContent =
        action +
        " • Urgency: " +
        urgency +
        " • Allocation: " +
        allocation +
        " • Threat: " +
        threat;
}


}

/* =====================================================
SCAN CONTROL PANEL
===================================================== */

function updateScanControl() {


const record = state.nextScan;

if (!record) {
    return;
}

const emitterElement =
    getElement("control-emitter");

const orderElement =
    getElement("control-order");

const threatScoreElement =
    getElement("control-threat-score");

const priorityElement =
    getElement("control-priority");

const activityElement =
    getElement("control-activity");

const aiElement =
    getElement("control-ai");

const actionElement =
    getElement("control-action");

if (emitterElement) {
    emitterElement.textContent =
        record.emitter_id !== undefined
            ? String(record.emitter_id)
            : "—";
}

if (orderElement) {
    orderElement.textContent =
        record.scan_order !== undefined
            ? String(record.scan_order)
            : "—";
}

if (threatScoreElement) {
    threatScoreElement.textContent =
        formatNumber(record.threat_score, 3);
}

if (priorityElement) {
    priorityElement.textContent =
        formatNumber(record.priority_score, 3);
}

if (activityElement) {
    activityElement.textContent =
        record.activity_state || "—";
}

if (aiElement) {
    aiElement.textContent =
        record.lstm_prediction_status || "—";
}

if (actionElement) {
    actionElement.textContent =
        record.scan_action || "—";
}


}

/* =====================================================
SCAN STRATEGY TABLE
===================================================== */

function updateStrategyTable() {


const tableBody =
    getElement("scan-strategy-body") ||
    getElement("strategy-body") ||
    getElement("scan-table-body");

if (!tableBody) {
    return;
}

tableBody.innerHTML = "";

const records =
    state.strategy.slice().sort(function(a, b) {

        const priorityA =
            safeNumber(a.priority_score, -Infinity);

        const priorityB =
            safeNumber(b.priority_score, -Infinity);

        return priorityB - priorityA;
    });

records.forEach(function(record) {

    const row = document.createElement("tr");

    const emitterCell =
        document.createElement("td");

    const threatCell =
        document.createElement("td");

    const priorityCell =
        document.createElement("td");

    const urgencyCell =
        document.createElement("td");

    const dwellCell =
        document.createElement("td");

    const aiCell =
        document.createElement("td");

    emitterCell.textContent =
        record.emitter_id !== undefined &&
        record.emitter_id !== null
            ? String(record.emitter_id)
            : "—";

    threatCell.appendChild(
        createThreatBadge(
            record.threat_level
        )
    );

    priorityCell.textContent =
        formatNumber(
            record.priority_score,
            3
        );

    urgencyCell.textContent =
        formatNumber(
            record.scan_urgency,
            4
        );

    dwellCell.textContent =
        formatNumber(
            record.dwell_weight,
            4
        );

    aiCell.appendChild(
        createAIStatusBadge(
            record.lstm_prediction_status
        )
    );

    row.appendChild(emitterCell);
    row.appendChild(threatCell);
    row.appendChild(priorityCell);
    row.appendChild(urgencyCell);
    row.appendChild(dwellCell);
    row.appendChild(aiCell);

    tableBody.appendChild(row);
});

const countElement =
    getElement("strategy-count");

if (countElement) {
    countElement.textContent =
        String(records.length) +
        " emitters";
}

if (records.length === 0) {

    const row =
        document.createElement("tr");

    const cell =
        document.createElement("td");

    cell.colSpan = 6;

    cell.textContent =
        "No scan strategy data available.";

    row.appendChild(cell);

    tableBody.appendChild(row);
}


}

/* =====================================================
STATUS PANEL
===================================================== */

function updateStatusPanel() {


const sourceElement =
    getElement("scan-source");

const updateElement =
    getElement("scan-last-update");

const messageElement =
    getElement("scan-system-message");

if (sourceElement) {
    sourceElement.textContent =
        "FastAPI backend scan strategy data";
}

if (updateElement) {

    if (state.lastUpdate) {

        updateElement.textContent =
            state.lastUpdate.toLocaleTimeString();

    } else {

        updateElement.textContent =
            "—";
    }
}

if (messageElement) {

    messageElement.textContent =
        String(state.strategy.length) +
        " emitters available in the dynamic scan strategy.";
}


}

/* =====================================================
LOAD DATA
===================================================== */

async function loadScanData() {


try {

    const results = await Promise.all([
        getNextScan(),
        getScanStrategy(),
        getHealth()
    ]);

    const nextData = results[0];

    const strategyData = results[1];

    state.nextScan =
        getNextScanRecord(nextData);

    const strategyRecords =
        normalizeArray(strategyData);

    state.strategy =
        mergeScanData(
            strategyRecords,
            state.nextScan
        );

    state.lastUpdate =
        new Date();

    updateConnectionStatus(true);

    updateSummary();
    updateAIDecision();
    updateScanControl();
    updateStrategyTable();
    updateStatusPanel();

    const apiStatus =
        getElement("api-status");

    if (apiStatus) {
        apiStatus.textContent =
            "ONLINE";
    }

    const systemStatus =
        getElement("system-status");

    if (systemStatus) {
        systemStatus.textContent =
            "SYSTEM ONLINE";
    }

} catch (error) {

    console.error(
        "Smart Scan data loading failed:",
        error
    );

    updateConnectionStatus(false);

    const apiStatus =
        getElement("api-status");

    if (apiStatus) {
        apiStatus.textContent =
            "OFFLINE";
    }

    const systemStatus =
        getElement("system-status");

    if (systemStatus) {
        systemStatus.textContent =
            "SYSTEM OFFLINE";
    }

    const messageElement =
        getElement("scan-system-message");

    if (messageElement) {

        messageElement.textContent =
            "Unable to load scan strategy data from the FastAPI backend.";
    }
}


}

/* =====================================================
SYSTEM CLOCK
===================================================== */

function updateClock() {

const clockElement =
    document.querySelector(".system-time") ||
    getElement("system-time");

if (!clockElement) {
    return;
}

const now = new Date();

clockElement.textContent =
    now.toLocaleTimeString();

}

/* =====================================================
CONFIGURATION DISPLAY
===================================================== */

function updateConfiguration() {


const configElement =
    getElement("config-name");

if (!configElement) {
    return;
}

if (!configElement.textContent.trim()) {

    configElement.textContent =
        "ACTIVE CONFIGURATION";
}


}

/* =====================================================
NAVIGATION
===================================================== */

function setupNavigation() {


const links =
    document.querySelectorAll(
        "nav a, .nav-link"
    );

links.forEach(function(link) {

    link.addEventListener(
        "click",
        function() {

            links.forEach(function(item) {

                item.classList.remove(
                    "active"
                );
            });

            link.classList.add("active");
        }
    );
});

}

/* =====================================================
INITIALIZATION
===================================================== */

document.addEventListener(
"DOMContentLoaded",
function() {


    setupNavigation();

    updateConfiguration();

    updateClock();

    loadScanData();

    setInterval(
        updateClock,
        1000
    );

    setInterval(
        loadScanData,
        10000
    );
}


);
