const API_BASE = "http://localhost:8000/api/v1";

const form = document.getElementById("assessmentForm");
const submitButton = document.getElementById("submitButton");
const apiStatus = document.getElementById("apiStatus");
const errorBox = document.getElementById("errorBox");
const resultSection = document.getElementById("resultSection");

async function checkApiHealth() {
    try {
        const response = await fetch(`${API_BASE}/health`);

        if (!response.ok) {
            throw new Error("API returned an error.");
        }

        apiStatus.textContent = "API Online";
        apiStatus.className = "status online";
    } catch (error) {
        apiStatus.textContent = "API Offline";
        apiStatus.className = "status offline";
    }
}

function showError(message) {
    errorBox.textContent = message;
    errorBox.classList.remove("hidden");
}

function hideError() {
    errorBox.textContent = "";
    errorBox.classList.add("hidden");
}

function setLoading(loading) {
    submitButton.disabled = loading;

    if (loading) {
        submitButton.textContent = "Running Assessment...";
    } else {
        submitButton.textContent = "Run Regulatory Assessment";
    }
}

function getFormData() {
    return {
        product_name: document.getElementById("product_name").value.trim(),

        intended_medical_purpose:
            document.getElementById(
                "intended_medical_purpose"
            ).value.trim(),

        software_role:
            document.getElementById("software_role").value.trim() || null,

        associated_device_class:
            document.getElementById(
                "associated_device_class"
            ).value,

        software_type_indicator:
            document.getElementById(
                "software_type_indicator"
            ).value,

        significance_of_information:
            document.getElementById(
                "significance_of_information"
            ).value,

        healthcare_situation:
            document.getElementById(
                "healthcare_situation"
            ).value,

        target_user:
            document.getElementById("target_user").value,

        operating_environment:
            document.getElementById(
                "operating_environment"
            ).value,

        degree_of_automation:
            document.getElementById(
                "degree_of_automation"
            ).value
    };
}

function displayEvidence(evidence) {
    const container = document.getElementById("evidenceList");

    container.innerHTML = "";

    if (!evidence || evidence.length === 0) {
        container.innerHTML = `
            <p class="muted">
                No regulatory evidence was retrieved.
            </p>
        `;
        return;
    }

    evidence.forEach((item, index) => {
        const article = document.createElement("article");
        article.className = "evidence-item";

        const header = document.createElement("div");
        header.className = "evidence-header";

        const title = document.createElement("strong");
        title.textContent =
            `${index + 1}. ${item.document_id}`;

        const page = document.createElement("span");
        page.textContent =
            `Page ${item.page_number}`;

        header.appendChild(title);
        header.appendChild(page);

        const similarity = document.createElement("small");

        if (item.similarity_score !== undefined) {
            similarity.textContent =
                `Similarity: ${Number(
                    item.similarity_score
                ).toFixed(3)}`;
        }

        const text = document.createElement("p");
        text.textContent = item.text || "";

        article.appendChild(header);
        article.appendChild(similarity);
        article.appendChild(text);

        container.appendChild(article);
    });
}

function displayResult(data) {
    const assessment = data.assessment || data;

    document.getElementById("resultProduct").textContent =
        assessment.product_name || "Assessment";

    document.getElementById("resultStatus").textContent =
        assessment.status ||
        assessment.decision_status ||
        "UNKNOWN";

    document.getElementById("softwareClassification").textContent =
        assessment.software_classification ||
        assessment.software_type ||
        "UNKNOWN";

    document.getElementById("riskClassification").textContent =
        assessment.risk_classification ||
        "UNKNOWN";

    document.getElementById("decisionMethod").textContent =
        assessment.decision_method ||
        "UNKNOWN";

    document.getElementById("ruleId").textContent =
        assessment.risk_rule_id ||
        assessment.rule_id ||
        "N/A";

    document.getElementById("decisionReason").textContent =
        assessment.reason ||
        assessment.decision_reason ||
        "No decision reason supplied.";

    document.getElementById("llmReasoning").textContent =
        assessment.llm_reasoning ||
        "No AI reasoning was returned.";

    document.getElementById("decisionTrace").textContent =
        JSON.stringify(
            assessment.decision_trace || {},
            null,
            2
        );

    displayEvidence(
        assessment.regulatory_evidence || []
    );

    resultSection.classList.remove("hidden");

    resultSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

async function runAssessment(payload) {
    const response = await fetch(
        `${API_BASE}/assess`,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            data.message ||
            "Assessment processing failed."
        );
    }

    return data;
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    hideError();
    setLoading(true);

    try {
        const payload = getFormData();

        const result = await runAssessment(payload);

        displayResult(result);

    } catch (error) {
        console.error(error);

        showError(
            error.message ||
            "Unable to complete the assessment."
        );

    } finally {
        setLoading(false);
    }
});

checkApiHealth();

setInterval(
    checkApiHealth,
    30000
);
