const API_BASE = "http://127.0.0.1:8000";

const predictForm = document.getElementById("predictForm");
const resultBox = document.getElementById("resultBox");
const historyBody = document.getElementById("historyBody");

// পেজ লোড হলেই হিস্ট্রি দেখাবে
document.addEventListener("DOMContentLoaded", loadHistory);

predictForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const payload = {
        student_name: document.getElementById("student_name").value.trim(),
        study_hours: parseFloat(document.getElementById("study_hours").value),
        attendance: parseFloat(document.getElementById("attendance").value),
        previous_score: parseFloat(document.getElementById("previous_score").value),
    };

    try {
        const res = await fetch(`${API_BASE}/predict`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        if (!res.ok) {
            const err = await res.json();
            alert("Error: " + (err.detail || "Invalid input"));
            return;
        }

        const data = await res.json();
        resultBox.classList.remove("hidden");
        resultBox.innerHTML = `
            <strong>${data.student_name}</strong> → Predicted Final Score:
            <strong>${data.predicted_score}%</strong> | Status: <strong>${data.risk_level}</strong>
        `;

        predictForm.reset();
        loadHistory();
    } catch (error) {
        alert("Backend server is not running! Start FastAPI on port 8000.");
        console.error(error);
    }
});

async function loadHistory() {
    try {
        const res = await fetch(`${API_BASE}/history`);
        const json = await res.json();

        if (json.data.length === 0) {
            historyBody.innerHTML = `<tr><td colspan="8" style="text-align:center;">No records yet.</td></tr>`;
            return;
        }

        historyBody.innerHTML = json.data
            .map(
                (row) => `
                <tr>
                    <td>${row.id}</td>
                    <td>${row.student_name}</td>
                    <td>${row.study_hours}</td>
                    <td>${row.attendance}%</td>
                    <td>${row.previous_score}</td>
                    <td><strong>${row.predicted_score}%</strong></td>
                    <td>${row.risk_level}</td>
                    <td><button class="delete-btn" onclick="deleteRecord(${row.id})">Delete</button></td>
                </tr>
            `
            )
            .join("");
    } catch (error) {
        historyBody.innerHTML = `<tr><td colspan="8" style="text-align:center;color:red;">Failed to connect to API.</td></tr>`;
    }
}

async function deleteRecord(id) {
    if (!confirm(`Delete record #${id}?`)) return;
    await fetch(`${API_BASE}/history/${id}`, { method: "DELETE" });
    loadHistory();
}