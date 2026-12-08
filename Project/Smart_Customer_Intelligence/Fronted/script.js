
const API_URL = "http://127.0.0.1:8000";

let customerData = null;
let spendingChart = null;

// Get customer input
function getCustomerData() {
    return {
        Fresh: Number(document.getElementById("Fresh").value),
        Milk: Number(document.getElementById("Milk").value),
        Grocery: Number(document.getElementById("Grocery").value),
        Frozen: Number(document.getElementById("Frozen").value),
        Detergents_Paper: Number(document.getElementById("Detergents_Paper").value),
        Delicassen: Number(document.getElementById("Delicassen").value)
    };
}


// Display spending chart
function showChart(data) {
    const ctx = document.getElementById("spendingChart");

    if (spendingChart) {
        spendingChart.destroy();
    }

    spendingChart = new Chart(ctx, {
        type: "bar",
        data: {
            labels: Object.keys(data),
            datasets: [{
                label: "Customer Spending",
                data: Object.values(data),
                backgroundColor: "#38bdf8",
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    labels: {
                        color: "#ffffff"
                    }
                }
            },
            scales: {
                x: {
                    ticks: { color: "#ffffff" },
                    grid: { color: "#334155" }
                },
                y: {
                    beginAtZero: true,
                    ticks: { color: "#ffffff" },
                    grid: { color: "#334155" }
                }
            }
        }
    });
}


// ML Prediction
document.getElementById("customerForm").addEventListener("submit", async function (event) {

    event.preventDefault();

    customerData = getCustomerData();

    const result = document.getElementById("predictionResult");

    result.textContent = "Predicting customer category...";

    try {
        const response = await fetch(`${API_URL}/predict`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(customerData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Prediction failed");
        }

        result.textContent =
            `Predicted Channel: ${data.predicted_channel}\n` +
            `Customer Category: ${data.customer_category}`;

        showChart(customerData);

    } catch (error) {
        result.textContent = "Error: " + error.message;
    }
});


// Gemini AI Insights
document.getElementById("insightBtn").addEventListener("click", async function () {

    const result = document.getElementById("insightResult");

    if (!customerData) {
        result.textContent = "Please predict a customer first.";
        return;
    }

    const question = document.getElementById("question").value.trim();

    if (!question) {
        result.textContent = "Please enter a question.";
        return;
    }

    result.textContent = "Gemini AI is analyzing customer data...";

    try {
        const response = await fetch(`${API_URL}/insights`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question,
                customer: customerData
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Gemini request failed");
        }

        result.textContent = data.gemini_insights;

    } catch (error) {
        result.textContent = "Error: " + error.message;
    }
});

document.getElementById("uploadBtn").addEventListener("click", async function () {

    const fileInput = document.getElementById("csvFile");
    const result = document.getElementById("csvResult");

    const file = fileInput.files[0];

    if (!file) {
        result.textContent = "Please select a CSV file first.";
        return;
    }

    if (!file.name.toLowerCase().endsWith(".csv")) {
        result.textContent = "Please select a valid CSV file.";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    result.textContent = "Uploading and analyzing customers...";

    try {
        const response = await fetch(`${API_URL}/upload-csv`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "CSV upload failed");
        }

        result.textContent =
            `Total Customers: ${data.total_customers}\n\n` +
            JSON.stringify(data.predictions, null, 2);

    } catch (error) {
        result.textContent = "Error: " + error.message;
    }

});

