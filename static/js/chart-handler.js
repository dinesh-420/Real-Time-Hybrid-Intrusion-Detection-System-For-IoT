
// ==========================================
// IoT IDS - Threat Summary Chart
// Signature-Based vs Anomaly-Based
// ==========================================

let alertChart;

async function fetchAlertsAndUpdateChart() {

    try {

        const response = await fetch('/get_alerts');

        if (!response.ok) {
            throw new Error("Failed to fetch alerts");
        }

        const data = await response.text();

        const lines = data.split('\n');

        let signatureCount = 0;
        let anomalyCount = 0;

        lines.forEach(line => {

            const message = line.toLowerCase();

            // Signature-Based Detection
            if (
                message.includes("signature-based detection")
            ) {

                signatureCount++;

            }

            // Anomaly-Based Detection
            else if (
                message.includes("high temperature warning") ||
                message.includes("low temperature warning") ||
                message.includes("anomaly detected:")
            ) {

                anomalyCount++;

            }

        });

        const chartData = {

            labels: [
                "Signature-Based Detection",
                "Anomaly-Based Detection"
            ],

            datasets: [{

                label: "Threats Detected",

                data: [
                    signatureCount,
                    anomalyCount
                ],

                backgroundColor: [
                    "#dc3545",
                    "#ffc107"
                ],

                borderWidth: 1

            }]

        };

        if (alertChart) {

            alertChart.data = chartData;
            alertChart.update();

        } else {

            const canvas = document.getElementById("alertChart");

            if (!canvas) {
                console.error("Chart canvas not found");
                return;
            }

            alertChart = new Chart(
                canvas.getContext("2d"),
                {

                    type: "bar",

                    data: chartData,

                    options: {

                        responsive: true,

                        scales: {

                            y: {
                                beginAtZero: true,
                                ticks: {
                                    stepSize: 1
                                }
                            }

                        },

                        plugins: {

                            legend: {
                                display: false
                            },

                            title: {
                                display: true,
                                text: "Signature vs Anomaly Detection"
                            }

                        }

                    }

                }
            );

        }

    } catch (error) {

        console.error("Chart update error:", error);

    }

}


// Initial loading
fetchAlertsAndUpdateChart();

// Refresh every 5 seconds
setInterval(fetchAlertsAndUpdateChart, 5000);
