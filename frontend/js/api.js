// ============================================================
// Smart EW Scan Strategy
// Frontend API Communication Layer
// ============================================================

// Change this ONE value if the backend URL changes.
const API_BASE_URL = "http://127.0.0.1:8000";


// ============================================================
// GENERIC API REQUEST
// ============================================================

async function apiRequest(endpoint) {
    const url = `${API_BASE_URL}${endpoint}`;

    try {
        const response = await fetch(url);

        if (!response.ok) {
            let errorMessage = `API request failed (${response.status})`;

            try {
                const errorData = await response.json();

                if (errorData.detail) {
                    errorMessage = errorData.detail;
                }
            } catch {
                // Ignore JSON parsing errors for error responses.
            }

            throw new Error(errorMessage);
        }

        return await response.json();

    } catch (error) {

        console.error(`API Error: ${endpoint}`, error);

        throw error;
    }
}


// ============================================================
// HEALTH
// ============================================================

async function getHealth() {
    return apiRequest("/api/health");
}


// ============================================================
// OVERVIEW
// ============================================================

async function getOverview() {
    return apiRequest("/api/overview");
}


// ============================================================
// EMITTERS
// ============================================================

async function getEmitters() {
    return apiRequest("/api/emitters");
}


// ============================================================
// SINGLE EMITTER
// ============================================================

async function getEmitter(emitterId) {

    if (
        emitterId === undefined ||
        emitterId === null ||
        emitterId === ""
    ) {
        throw new Error("Emitter ID is required.");
    }

    return apiRequest(
        `/api/emitter/${encodeURIComponent(emitterId)}`
    );
}


// ============================================================
// THREATS
// ============================================================

async function getThreats() {
    return apiRequest("/api/threats");
}


// ============================================================
// NEXT SCAN
// ============================================================

async function getNextScan() {
    return apiRequest("/api/scan/next");
}


// ============================================================
// COMPLETE SCAN STRATEGY
// ============================================================

async function getScanStrategy() {
    return apiRequest("/api/scan/strategy");
}


// ============================================================
// MODEL PERFORMANCE
// ============================================================

async function getPerformance() {
    return apiRequest("/api/performance");
}


// ============================================================
// ANALYTICS
// ============================================================

async function getAnalytics() {
    return apiRequest("/api/analytics");
}


// ============================================================
// SYSTEM
// ============================================================

async function getSystem() {
    return apiRequest("/api/system");
}


// ============================================================
// VALIDATION
// ============================================================

async function getValidation() {
    return apiRequest("/api/validation");
}