document.addEventListener("DOMContentLoaded", async function () {

    try {

        const analyticsData = await getAnalytics();

        const performanceData = await getPerformance();

        console.log("ANALYTICS DATA:", analyticsData);
        console.log("PERFORMANCE DATA:", performanceData);

        updateSummary(analyticsData, performanceData);
        updateTrainingHistory(analyticsData, performanceData);
        updatePredictionPerformance(analyticsData);
        updateEmitterMetrics(analyticsData);
        updateAnalyticsStatus(analyticsData);

    } catch (error) {

        console.error("Analytics loading failed:", error);

        const status =
            document.getElementById("analyticsStatus");

        if (status) {
            status.textContent =
                "ANALYTICS DATA UNAVAILABLE";
        }
    }
});




function getValue(obj, keys, fallback) {

    if (!obj) {
        return fallback;
    }

    for (const key of keys) {

        if (
            obj[key] !== undefined &&
            obj[key] !== null &&
            obj[key] !== ""
        ) {
            return obj[key];
        }
    }

    return fallback;
}


function formatNumber(value, decimals) {

    if (
        value === null ||
        value === undefined ||
        isNaN(value)
    ) {
        return "—";
    }

    return Number(value).toLocaleString("en-IN", {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    });
}


function formatInteger(value) {

    if (
        value === null ||
        value === undefined ||
        isNaN(value)
    ) {
        return "—";
    }

    return Number(value).toLocaleString("en-IN");
}


/* =========================
   SUMMARY
========================= */


function updateSummary(data, performanceData) {

    const metrics =
        performanceData || {};

    const trainingElement =
        document.getElementById("training-samples");

    const testElement =
        document.getElementById("test-samples");

    const maeElement =
        document.getElementById("analytics-mae");

    const rmseElement =
        document.getElementById("analytics-rmse");


    const trainingSamples =
        metrics.training_samples;

    const testSamples =
        metrics.test_samples;

    const maeImprovement =
        metrics.mae_improvement_percent;

    const rmseImprovement =
        metrics.rmse_improvement_percent;


    if (trainingElement) {

        trainingElement.textContent =
            trainingSamples !== undefined &&
            trainingSamples !== null
                ? formatInteger(trainingSamples)
                : "—";
    }


    if (testElement) {

        testElement.textContent =
            testSamples !== undefined &&
            testSamples !== null
                ? formatInteger(testSamples)
                : "—";
    }


    if (maeElement) {

        maeElement.textContent =
            maeImprovement !== undefined &&
            maeImprovement !== null
                ? Number(maeImprovement).toFixed(2) + "%"
                : "—";
    }


    if (rmseElement) {

        rmseElement.textContent =
            rmseImprovement !== undefined &&
            rmseImprovement !== null
                ? Number(rmseImprovement).toFixed(2) + "%"
                : "—";
    }
}



/* =========================
   TRAINING HISTORY
========================= */

function updateTrainingHistory(data) {

    const history =
        Array.isArray(data.training_history)
            ? data.training_history
            : [];


    const statusElement =
        document.getElementById("training-status");

    const historyElement =
        document.getElementById("trainingHistory");

    const modelElement =
        document.getElementById("modelInfo");


    if (historyElement) {

        if (history.length === 0) {

            historyElement.textContent =
                "UNAVAILABLE";

        } else {

            historyElement.innerHTML =
                "<div>AVAILABLE</div>" +
                "<small>Recorded Epochs: " +
                history.length +
                "</small>";
        }
    }


    if (statusElement) {

        if (history.length === 0) {

            statusElement.textContent =
                "NO TRAINING HISTORY";

        } else {

            const finalEpoch =
                history[history.length - 1];

            const finalLoss =
                getValue(
                    finalEpoch,
                    ["loss"],
                    null
                );

            const finalValLoss =
                getValue(
                    finalEpoch,
                    ["val_loss"],
                    null
                );


            statusElement.innerHTML =
                "<div>AVAILABLE</div>" +
                "<small>FINAL TRAINING LOSS: " +
                formatNumber(finalLoss, 4) +
                "</small>" +
                "<small>FINAL VALIDATION LOSS: " +
                formatNumber(finalValLoss, 4) +
                "</small>";
        }
    }


    if (modelElement) {

        const model =
            getValue(
                data,
                [
                    "model",
                    "model_name"
                ],
                "LSTM_v2"
            );


        const target =
            getValue(
                data,
                [
                    "target",
                    "target_variable"
                ],
                "log1p(emitter_pri)"
            );


        const sequenceLength =
            getValue(
                data,
                [
                    "sequence_length",
                    "seq_length"
                ],
                null
            );


        const features =
            getValue(
                data,
                [
                    "number_of_features",
                    "features",
                    "feature_count"
                ],
                null
            );


        modelElement.innerHTML =
            "<div><strong>MODEL</strong> " +
            model +
            "</div>" +

            "<div><strong>TARGET</strong> " +
            target +
            "</div>" +

            "<div><strong>SEQUENCE LENGTH</strong> " +
            (
                sequenceLength !== null
                    ? sequenceLength
                    : "10"
            ) +
            "</div>" +

            "<div><strong>FEATURES</strong> " +
            (
                features !== null
                    ? features
                    : "5"
            ) +
            "</div>";
    }
}


/* =========================
   PREDICTIONS
========================= */

function updatePredictionPerformance(data) {

    const predictions =
        Array.isArray(data.predictions)
            ? data.predictions
            : [];


    const countElement =
        document.getElementById("prediction-count");

    const tableBody =
        document.getElementById(
            "predictionTableBody"
        );


    if (countElement) {

        countElement.textContent =
            formatInteger(predictions.length);
    }


    if (!tableBody) {
        return;
    }


    tableBody.innerHTML = "";


    const displayLimit = 50;


    const rowsToDisplay =
        predictions.slice(
            0,
            displayLimit
        );


    rowsToDisplay.forEach(function (row) {

        const tr =
            document.createElement("tr");


        const emitterId =
            getValue(
                row,
                ["emitter_id"],
                "—"
            );


        const actual =
            getValue(
                row,
                ["actual_pri"],
                null
            );


        const predicted =
            getValue(
                row,
                ["predicted_pri"],
                null
            );


        const error =
            getValue(
                row,
                ["absolute_error"],
                null
            );


        tr.innerHTML =
            "<td>" +
            emitterId +
            "</td>" +

            "<td>" +
            formatNumber(actual, 2) +
            "</td>" +

            "<td>" +
            formatNumber(predicted, 2) +
            "</td>" +

            "<td>" +
            formatNumber(error, 2) +
            "</td>" +

            "<td>" +
            "<span class=\"status-badge\">" +
            "AI PREDICTION" +
            "</span>" +
            "</td>";


        tableBody.appendChild(tr);
    });


    if (predictions.length > displayLimit) {

        const tr =
            document.createElement("tr");


        tr.innerHTML =
            "<td colspan=\"5\" " +
            "style=\"text-align:center; padding:18px;\">" +

            "Showing first " +
            displayLimit +
            " of " +

            formatInteger(predictions.length) +
            " predictions" +

            "</td>";


        tableBody.appendChild(tr);
    }
}


/* =========================
   PER-EMITTER METRICS
========================= */

function updateEmitterMetrics(data) {
    const countEl = document.getElementById("emitter-metrics-count");
    const body = document.getElementById("emitterMetricsBody");

    const metrics = Array.isArray(data.per_emitter_metrics)
        ? data.per_emitter_metrics
        : [];

    if (countEl) {
        countEl.textContent = metrics.length;
    }

    if (!body) {
        return;
    }

    if (metrics.length === 0) {
        body.innerHTML =
            '<tr><td colspan="4">PER-EMITTER DATA UNAVAILABLE</td></tr>';
        return;
    }

    body.innerHTML = "";

    metrics.forEach(function (item) {
        const row = document.createElement("tr");

        const emitterId = item.emitter_id !== undefined
            ? item.emitter_id
            : "—";

        const mae = Number(item.lstm_mae);
        const rmse = Number(item.lstm_rmse);
        const samples = item.test_samples !== undefined
            ? item.test_samples
            : "—";

        const maeText = Number.isFinite(mae)
            ? mae.toLocaleString("en-IN", {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            })
            : "—";

        const rmseText = Number.isFinite(rmse)
            ? rmse.toLocaleString("en-IN", {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            })
            : "—";

        row.innerHTML =
            "<td>" + emitterId + "</td>" +
            "<td>" + maeText + "</td>" +
            "<td>" + rmseText + "</td>" +
            "<td>" + samples + "</td>";

        body.appendChild(row);
    });
}


/* =========================
   STATUS
========================= */

function updateAnalyticsStatus(data) {

    const statusElement =
        document.getElementById(
            "analyticsStatus"
        );


    if (!statusElement) {
        return;
    }


    const history =
        Array.isArray(data.training_history)
            ? data.training_history
            : [];


    const predictions =
        Array.isArray(data.predictions)
            ? data.predictions
            : [];


    if (
        history.length > 0 &&
        predictions.length > 0
    ) {

        statusElement.textContent =
            "ANALYTICS DATA AVAILABLE";

    } else {

        statusElement.textContent =
            "PARTIAL ANALYTICS DATA";
    }
}

