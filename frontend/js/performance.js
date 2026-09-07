/* =========================================================
   SMART-EW PERFORMANCE PAGE
   ========================================================= */

console.log("SMART-EW Performance page starting...");


/* =========================================================
   FORMATTING FUNCTIONS
   ========================================================= */

function formatNumber(value) {

    if (
        value === null ||
        value === undefined ||
        value === "" ||
        Number.isNaN(Number(value))
    ) {
        return "—";
    }

    return Number(value).toLocaleString(
        "en-IN",
        {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        }
    );
}


function formatPercent(value) {

    if (
        value === null ||
        value === undefined ||
        value === "" ||
        Number.isNaN(Number(value))
    ) {
        return "—";
    }

    return Number(value).toFixed(2) + "%";
}


function formatLabel(key) {

    if (!key) {
        return "";
    }

    return String(key)
        .replace(/_/g, " ")
        .replace(/\b\w/g, function (letter) {
            return letter.toUpperCase();
        });
}


function safeValue(value) {

    if (
        value === null ||
        value === undefined ||
        value === ""
    ) {
        return "—";
    }

    if (typeof value === "object") {

        try {
            return JSON.stringify(value);
        }
        catch (error) {
            return "—";
        }

    }

    if (typeof value === "number") {

        return Number(value).toLocaleString(
            "en-IN",
            {
                maximumFractionDigits: 4
            }
        );

    }

    return String(value);
}


/* =========================================================
   PERFORMANCE DATA
   ========================================================= */

async function loadPerformanceData() {

    try {

        const data = await getPerformance();

        console.log(
            "PERFORMANCE DATA:",
            data
        );


        if (!data) {

            console.error(
                "Performance data unavailable"
            );

            return;

        }


        /*
         * KPI VALUES
         */

        const maeValue =
            document.getElementById("maeValue");

        const rmseValue =
            document.getElementById("rmseValue");

        const maeImprovement =
            document.getElementById("maeImprovement");

        const rmseImprovement =
            document.getElementById("rmseImprovement");


        if (maeValue) {

            maeValue.textContent =
                formatNumber(data.lstm_mae);

        }


        if (rmseValue) {

            rmseValue.textContent =
                formatNumber(data.lstm_rmse);

        }


        if (maeImprovement) {

            maeImprovement.textContent =
                formatPercent(
                    data.mae_improvement_percent
                );

        }


        if (rmseImprovement) {

            rmseImprovement.textContent =
                formatPercent(
                    data.rmse_improvement_percent
                );

        }


        /*
         * MODEL COMPARISON TABLE
         */

        updatePerformanceTable(data);


        /*
         * MODEL CONFIGURATION
         */

        updateModelConfiguration(data);


        /*
         * TRAINING / TESTING DATA
         */

        updateTrainingData(data);


        /*
         * SYSTEM STATUS
         */

        updatePerformanceStatus(data);


    }
    catch (error) {

        console.error(
            "Performance loading error:",
            error
        );

    }

}


/* =========================================================
   MODEL COMPARISON TABLE
   ========================================================= */

function updatePerformanceTable(data) {


    const tableLstmMae =
        document.getElementById(
            "tableLstmMae"
        );

    const tableNaiveMae =
        document.getElementById(
            "tableNaiveMae"
        );

    const tableMaeImprovement =
        document.getElementById(
            "tableMaeImprovement"
        );


    const tableLstmMse =
        document.getElementById(
            "tableLstmMse"
        );

    const tableNaiveMse =
        document.getElementById(
            "tableNaiveMse"
        );


    const tableLstmRmse =
        document.getElementById(
            "tableLstmRmse"
        );

    const tableNaiveRmse =
        document.getElementById(
            "tableNaiveRmse"
        );

    const tableRmseImprovement =
        document.getElementById(
            "tableRmseImprovement"
        );


    /*
     * MAE
     */

    if (tableLstmMae) {

        tableLstmMae.textContent =
            formatNumber(
                data.lstm_mae
            );

    }


    if (tableNaiveMae) {

        tableNaiveMae.textContent =
            formatNumber(
                data.naive_mae
            );

    }


    if (tableMaeImprovement) {

        tableMaeImprovement.textContent =
            formatPercent(
                data.mae_improvement_percent
            );

    }


    /*
     * MSE
     */

    if (tableLstmMse) {

        tableLstmMse.textContent =
            formatNumber(
                data.lstm_mse
            );

    }


    if (tableNaiveMse) {

        tableNaiveMse.textContent =
            formatNumber(
                data.naive_mse
            );

    }


    /*
     * RMSE
     */

    if (tableLstmRmse) {

        tableLstmRmse.textContent =
            formatNumber(
                data.lstm_rmse
            );

    }


    if (tableNaiveRmse) {

        tableNaiveRmse.textContent =
            formatNumber(
                data.naive_rmse
            );

    }


    if (tableRmseImprovement) {

        tableRmseImprovement.textContent =
            formatPercent(
                data.rmse_improvement_percent
            );

    }

}


/* =========================================================
   MODEL CONFIGURATION
   ========================================================= */

function updateModelConfiguration(data) {

    const container =
        document.getElementById(
            "modelConfiguration"
        );


    if (!container) {
        return;
    }


    const rows = [

        {
            label: "MODEL",
            value: data.model
        },

        {
            label: "TARGET",
            value: data.target
        },

        {
            label: "TARGET INVERSE",
            value: data.target_inverse
        },

        {
            label: "SEQUENCE LENGTH",
            value: data.sequence_length
        },

        {
            label: "FEATURES",
            value: data.number_of_features
        },

        {
            label: "EPOCHS",
            value: data.epochs
        },

        {
            label: "BATCH SIZE",
            value: data.batch_size
        }

    ];


    container.innerHTML = "";


    rows.forEach(function (item) {

        const row =
            document.createElement("div");

        row.className =
            "data-row";


        const label =
            document.createElement("span");

        label.textContent =
            item.label;


        const value =
            document.createElement("strong");

        value.textContent =
            safeValue(item.value);


        row.appendChild(label);

        row.appendChild(value);

        container.appendChild(row);

    });

}


/* =========================================================
   TRAINING / TESTING DATA
   ========================================================= */

function updateTrainingData(data) {

    const container =
        document.getElementById(
            "trainingData"
        );


    if (!container) {
        return;
    }


    const rows = [

        {
            label: "TRAINING SAMPLES",
            value: data.training_samples
        },

        {
            label: "VALIDATION SAMPLES",
            value: data.validation_samples
        },

        {
            label: "TEST SAMPLES",
            value: data.test_samples
        },

        {
            label: "TRAIN RATIO",
            value: data.train_ratio !== undefined
                ? formatPercent(
                    Number(data.train_ratio) * 100
                )
                : "—"
        },

        {
            label: "VALIDATION RATIO",
            value: data.validation_ratio !== undefined
                ? formatPercent(
                    Number(data.validation_ratio) * 100
                )
                : "—"
        },

        {
            label: "TEST RATIO",
            value: data.test_ratio !== undefined
                ? formatPercent(
                    Number(data.test_ratio) * 100
                )
                : "—"
        }

    ];


    container.innerHTML = "";


    rows.forEach(function (item) {

        const row =
            document.createElement("div");

        row.className =
            "data-row";


        const label =
            document.createElement("span");

        label.textContent =
            item.label;


        const value =
            document.createElement("strong");

        value.textContent =
            safeValue(item.value);


        row.appendChild(label);

        row.appendChild(value);

        container.appendChild(row);

    });

}


/* =========================================================
   PERFORMANCE STATUS
   ========================================================= */

function updatePerformanceStatus(data) {

    const container =
        document.getElementById(
            "performanceStatus"
        );


    if (!container) {
        return;
    }


    container.innerHTML = "";


    const rows = [

        {
            label: "MODEL",
            value: data.model || "LSTM v2"
        },

        {
            label: "EVALUATION",
            value: "Completed"
        },

        {
            label: "MAE IMPROVEMENT",
            value: formatPercent(
                data.mae_improvement_percent
            )
        },

        {
            label: "RMSE IMPROVEMENT",
            value: formatPercent(
                data.rmse_improvement_percent
            )
        }

    ];


    rows.forEach(function (item) {

        const row =
            document.createElement("div");

        row.className =
            "data-row";


        const label =
            document.createElement("span");

        label.textContent =
            item.label;


        const value =
            document.createElement("strong");

        value.textContent =
            safeValue(item.value);


        row.appendChild(label);

        row.appendChild(value);

        container.appendChild(row);

    });

}


/* =========================================================
   VALIDATION RESULTS
   ========================================================= */

async function loadValidationResults() {

    const container =
        document.getElementById(
            "validationResults"
        );


    const countElement =
        document.getElementById(
            "validationCount"
        );


    if (!container) {
        return;
    }


    try {

        const data =
            await getValidation();


        console.log(
            "VALIDATION DATA:",
            data
        );


        if (!data) {

            container.innerHTML =
                '<div class="data-row">' +
                '<span>STATUS</span>' +
                '<strong>Data unavailable</strong>' +
                '</div>';

            return;

        }


        /*
         * Find the validation array.
         */

        let validationRows = null;


        if (Array.isArray(data)) {

            validationRows =
                data;

        }
        else if (
            Array.isArray(
                data.validation
            )
        ) {

            validationRows =
                data.validation;

        }
        else if (
            Array.isArray(
                data.results
            )
        ) {

            validationRows =
                data.results;

        }
        else if (
            Array.isArray(
                data.validation_results
            )
        ) {

            validationRows =
                data.validation_results;

        }


        /*
         * If validation is an array of objects,
         * show each object as a readable data row.
         */

        if (
            validationRows &&
            validationRows.length > 0
        ) {

            container.innerHTML = "";


            if (countElement) {

                countElement.textContent =
                    "COUNT " +
                    validationRows.length;

            }


            validationRows.forEach(
                function (item, index) {

                    const row =
                        document.createElement(
                            "div"
                        );

                    row.className =
                        "data-row";


                    const label =
                        document.createElement(
                            "span"
                        );

                    label.textContent =
                        "VALIDATION " +
                        (index + 1);


                    const value =
                        document.createElement(
                            "strong"
                        );


                    /*
                     * Object is converted to
                     * readable key/value text.
                     */

                    if (
                        typeof item === "object" &&
                        item !== null
                    ) {

                        const parts = [];


                        Object.keys(item).forEach(
                            function (key) {

                                parts.push(
                                    formatLabel(key) +
                                    ": " +
                                    safeValue(
                                        item[key]
                                    )
                                );

                            }
                        );


                        value.textContent =
                            parts.join(" | ");

                    }
                    else {

                        value.textContent =
                            safeValue(item);

                    }


                    row.appendChild(label);

                    row.appendChild(value);

                    container.appendChild(row);

                }
            );


            return;

        }


        /*
         * If API returns a simple object
         * instead of an array.
         */

        if (
            typeof data === "object"
        ) {

            container.innerHTML = "";


            if (countElement) {

                countElement.textContent =
                    "VALIDATION";

            }


            Object.keys(data).forEach(
                function (key) {

                    const valueData =
                        data[key];


                    /*
                     * Ignore nested arrays/objects
                     * that have already been handled.
                     */

                    if (
                        typeof valueData === "object" &&
                        valueData !== null
                    ) {

                        return;

                    }


                    const row =
                        document.createElement(
                            "div"
                        );

                    row.className =
                        "data-row";


                    const label =
                        document.createElement(
                            "span"
                        );

                    label.textContent =
                        formatLabel(key);


                    const value =
                        document.createElement(
                            "strong"
                        );

                    value.textContent =
                        safeValue(
                            valueData
                        );


                    row.appendChild(label);

                    row.appendChild(value);

                    container.appendChild(row);

                }
            );


            return;

        }


        container.innerHTML =
            '<div class="data-row">' +
            '<span>STATUS</span>' +
            '<strong>Validation data unavailable</strong>' +
            '</div>';

    }
    catch (error) {

        console.error(
            "Validation results error:",
            error
        );


        container.innerHTML =
            '<div class="data-row">' +
            '<span>STATUS</span>' +
            '<strong>Validation data unavailable</strong>' +
            '</div>';

    }

}


/* =========================================================
   INITIALIZE PERFORMANCE PAGE
   ========================================================= */

async function initializePerformancePage() {

    console.log(
        "Loading SMART-EW performance..."
    );


    await loadPerformanceData();

    await loadValidationResults();


    console.log(
        "SMART-EW Performance page ready."
    );

}


/* =========================================================
   START
   ========================================================= */

document.addEventListener(
    "DOMContentLoaded",
    function () {

        initializePerformancePage();

    }
);