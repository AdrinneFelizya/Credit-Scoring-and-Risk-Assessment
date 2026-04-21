function formatCompactNumber(value) {
    return new Intl.NumberFormat("en-US", {
        notation: "compact",
        maximumFractionDigits: 1
    }).format(value);
}

function getRiskPresentation(risk) {
    if (risk === "High") {
        return {
            cardClass: "risk-high",
            color: "#ff8a5b",
            guidance: "Your profile is currently in a higher-risk range, so debt balance and affordability need attention."
        };
    }

    if (risk === "Medium") {
        return {
            cardClass: "risk-medium",
            color: "#f0a93a",
            guidance: "Your profile sits in a moderate range with room to improve through stronger income-to-debt balance."
        };
    }

    return {
        cardClass: "risk-low",
        color: "#1ba672",
        guidance: "Your current profile looks stable with a healthier balance between income and debt."
    };
}

function renderMetrics(metrics) {
    const summary = document.getElementById("metricsSummary");
    const grid = document.getElementById("metricsGrid");

    if (!metrics.available) {
        summary.textContent = metrics.message || "Model metrics are not available right now.";
        grid.innerHTML = "";
        return;
    }

    const classZero = metrics.classification_report["0"] || {};
    const classOne = metrics.classification_report["1"] || {};
    const accuracy = (metrics.accuracy || 0) * 100;
    const precision = (classOne.precision || 0) * 100;
    const totalSupport = (metrics.classification_report["weighted avg"]?.support || 0);

    summary.textContent = `The Logistic Regression model was evaluated using a large dataset. The test split contains ${metrics.test_size.toLocaleString()} records, so these metrics are much more stable than a tiny sample.`;
    grid.innerHTML = `
        <div class="metric-tile">
            <span class="metric-label">Accuracy</span>
            <span class="metric-value">${accuracy.toFixed(1)}%</span>
        </div>
        <div class="metric-tile">
            <span class="metric-label">Precision</span>
            <span class="metric-value">${precision.toFixed(1)}%</span>
        </div>
        <div class="metric-visual">
            <div class="performance-chart">
                <div class="performance-bar">
                    <div class="performance-copy">
                        <span>Accuracy</span>
                        <span>${accuracy.toFixed(1)}%</span>
                    </div>
                    <div class="performance-track">
                        <div class="performance-fill accuracy-fill" style="width: ${accuracy}%"></div>
                    </div>
                </div>
                <div class="performance-bar">
                    <div class="performance-copy">
                        <span>Precision</span>
                        <span>${precision.toFixed(1)}%</span>
                    </div>
                    <div class="performance-track">
                        <div class="performance-fill precision-fill" style="width: ${precision}%"></div>
                    </div>
                </div>
                <p class="chart-note metrics-note">Test support: ${totalSupport.toLocaleString()} records. This is a large split, so these metrics reflect a stable evaluation.</p>
            </div>
        </div>
    `;
}

async function loadMetrics() {
    const summary = document.getElementById("metricsSummary");

    try {
        const response = await fetch("/metrics");
        if (!response.ok) {
            throw new Error(`Metrics request failed with status ${response.status}`);
        }
        const metrics = await response.json();
        renderMetrics(metrics);
    } catch (error) {
        summary.textContent = `Unable to load model metrics right now. ${error.message}`;
    }
}

document.getElementById("scoreForm").addEventListener("submit", async function(e) {
    e.preventDefault();
    const income = Number(document.getElementById("income").value);
    const debt = Number(document.getElementById("debt").value);
    const age = Number(document.getElementById("age").value);
    const resultCard = document.getElementById("result");

    resultCard.className = "result-card";
    resultCard.innerHTML = `
        <p class="result-kicker">Calculating</p>
        <h3>Reviewing your profile</h3>
        <p>We are estimating your score and risk level now.</p>
    `;

    const response = await fetch("/score", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({income, debt, age})
    });

    const result = await response.json();
    const riskPresentation = getRiskPresentation(result.risk);
    const debtRatio = income > 0 ? debt / income : 1;
    const normalizedRisk = Math.max(0, Math.min(100, Math.round(Number(result.risk_percent) || 0)));
    const maxFinancialValue = Math.max(income, debt, 1);
    const incomeWidth = (income / maxFinancialValue) * 100;
    const debtWidth = (debt / maxFinancialValue) * 100;

    resultCard.className = `result-card ${riskPresentation.cardClass}`;
    resultCard.style.setProperty("--risk-progress", `${normalizedRisk}%`);
    resultCard.style.setProperty("--risk-accent", riskPresentation.color);
    resultCard.innerHTML = `
        <p class="result-kicker">${result.risk} risk outlook</p>
        <h3>${riskPresentation.guidance}</h3>
        <div class="result-metrics">
            <div class="metric">
                <span class="metric-label">Credit score</span>
                <span class="metric-value">${Number(result.score).toFixed(0)}</span>
            </div>
            <div class="metric">
                <span class="metric-label">Risk band</span>
                <span class="metric-value">${result.risk}</span>
            </div>
        </div>
        <div class="result-visuals">
            <div class="chart-panel">
                <span class="chart-title">Risk gauge</span>
                <div class="risk-gauge" aria-label="Risk gauge chart">
                    <div class="gauge-ring">
                        <div class="gauge-center">
                            <span class="gauge-value">${normalizedRisk}%</span>
                            <span class="gauge-label">Estimated risk</span>
                        </div>
                    </div>
                </div>
                <p class="chart-note">This chart now reflects the same underlying risk logic as the Low or High risk label.</p>
            </div>
            <div class="chart-panel">
                <span class="chart-title">Income vs debt</span>
                <div class="mini-bars" aria-label="Income and debt comparison chart">
                    <div class="bar-row">
                        <div class="bar-copy">
                            <span class="bar-label">Income</span>
                            <span class="bar-number">${formatCompactNumber(income)}</span>
                        </div>
                        <div class="bar-track">
                            <div class="bar-fill income-fill" style="width: ${incomeWidth}%"></div>
                        </div>
                    </div>
                    <div class="bar-row">
                        <div class="bar-copy">
                            <span class="bar-label">Debt</span>
                            <span class="bar-number">${formatCompactNumber(debt)}</span>
                        </div>
                        <div class="bar-track">
                            <div class="bar-fill debt-fill" style="width: ${debtWidth}%"></div>
                        </div>
                    </div>
                </div>
                <p class="chart-note">Debt-to-income ratio: ${(debtRatio * 100).toFixed(1)}%. Lower is generally healthier, and higher ratios usually pull the score down.</p>
            </div>
        </div>
    `;
});

loadMetrics();
