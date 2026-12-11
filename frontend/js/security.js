
const API = "http://127.0.0.1:8000";

// Read the same token used by portal.js.
function getToken() {
    return sessionStorage.getItem("gatewatch_token")
        || localStorage.getItem("gatewatch_token")
        || localStorage.getItem("access_token")
        || localStorage.getItem("token");
}

function headers() {
    const token = getToken();

    return token
        ? { Authorization: `Bearer ${token}` }
        : {};
}

async function apiGet(path) {
    const token = getToken();

    if (!token) {
        throw new Error("No login session found. Please log in again.");
    }

    const response = await fetch(API + path, {
        headers: headers()
    });

    const data = await response.json().catch(() => ({}));

    if (response.status === 401) {
        throw new Error("Login expired. Please log in again.");
    }

    if (response.status === 403) {
        throw new Error("This account does not have Security access.");
    }

    if (!response.ok) {
        throw new Error(data.detail || `API error: ${response.status}`);
    }

    return data;
}

function showMessage(message) {
    const element = document.getElementById("message");
    if (element) element.textContent = message;
}

function formatDate(value) {
    if (!value) return "Not available";
    return new Date(value).toLocaleString();
}

// Load captured vehicle image securely.
async function loadImage(path, imageElement) {
    if (!path) return;

    const filename = path.split("/").pop();

    try {
        const response = await fetch(
            `${API}/api/security/images/${encodeURIComponent(filename)}`,
            { headers: headers() }
        );

        if (!response.ok) return;

        const blob = await response.blob();
        imageElement.src = URL.createObjectURL(blob);
    } catch (error) {
        console.error("Image loading failed:", error);
    }
}

// Load unknown vehicles.
async function loadUnknown() {
    const container = document.getElementById("unknownList");
    const records = await apiGet("/api/security/unknown");

    document.getElementById("unknownCount").textContent = records.length;

    if (!records.length) {
        container.innerHTML =
            '<p class="empty">No unknown vehicles detected.</p>';
        return;
    }

    container.innerHTML = "";

    records.forEach(item => {
        const card = document.createElement("div");
        card.className = "vehicle-card";

        const img = document.createElement("img");
        img.alt = "Captured vehicle";

        const info = document.createElement("div");
        info.className = "vehicle-info";

        const heading = document.createElement("h3");
        heading.textContent = item.detected_plate || "Plate unavailable";

        const type = document.createElement("p");
        type.textContent =
            `Vehicle type: ${item.vehicle_type || "Unknown"}`;

        const time = document.createElement("p");
        time.textContent =
            `Detected: ${formatDate(item.detection_timestamp)}`;

        const status = document.createElement("span");
        status.className = "status pending";
        status.textContent =
            (item.verification_status || "pending").toUpperCase();

        info.append(heading, type, time, status);
        card.append(img, info);
        container.append(card);

        loadImage(item.captured_image, img);
    });
}

// Load security alerts.
async function loadAlerts() {
    const container = document.getElementById("alertList");
    const alerts = await apiGet("/api/security/alerts");

    const pending = alerts.filter(
        item => item.alert_status === "unread"
    );

    document.getElementById("alertCount").textContent = pending.length;

    if (!alerts.length) {
        container.innerHTML =
            '<p class="empty">No security alerts.</p>';
        return;
    }

    container.innerHTML = "";

    alerts.forEach(item => {
        const card = document.createElement("div");
        card.className = "vehicle-card";

        const info = document.createElement("div");
        info.className = "vehicle-info";

        const heading = document.createElement("h3");
        heading.textContent = `Alert #${item.alert_id}`;

        const plate = document.createElement("p");
        plate.textContent =
            `Number plate: ${item.detected_plate || "Unknown"}`;

        const time = document.createElement("p");
        time.textContent =
            `Time: ${formatDate(item.alert_timestamp)}`;

        const status = document.createElement("p");
        status.textContent =
            `Status: ${item.alert_status}`;

        info.append(heading, plate, time, status);

        if (item.alert_status === "unread") {
            const button = document.createElement("button");
            button.className = "acknowledge";
            button.textContent = "Acknowledge Alert";
            button.onclick = () => acknowledgeAlert(item.alert_id);
            info.append(button);
        }

        card.append(info);
        container.append(card);
    });
}

// Acknowledge an alert.
async function acknowledgeAlert(id) {
    try {
        const response = await fetch(
            `${API}/api/security/alerts/${id}/acknowledge`,
            {
                method: "POST",
                headers: headers()
            }
        );

        const data = await response.json().catch(() => ({}));

        if (!response.ok) {
            throw new Error(data.detail || "Could not acknowledge alert.");
        }

        showMessage(`Alert #${id} acknowledged successfully.`);
        await loadDashboard();

    } catch (error) {
        showMessage(error.message);
    }
}

// Load vehicle entry history.
async function loadEntries() {
    const table = document.getElementById("entryTable");
    const entries = await apiGet("/api/security/entries");

    document.getElementById("totalEntries").textContent = entries.length;

    const known = entries.filter(
        item => item.entry_status === "known"
    ).length;

    document.getElementById("knownCount").textContent = known;

    if (!entries.length) {
        table.innerHTML =
            '<tr><td colspan="4">No vehicle entries recorded.</td></tr>';
        return;
    }

    table.innerHTML = "";

    entries.forEach(item => {
        const row = document.createElement("tr");

        const plate = document.createElement("td");
        plate.textContent = item.detected_plate || "Unknown";

        const type = document.createElement("td");
        type.textContent = item.vehicle_type || "Unknown";

        const status = document.createElement("td");
        status.textContent =
            (item.entry_status || "unknown").toUpperCase();

        status.className =
            item.entry_status === "known" ? "known" : "unknown";

        const time = document.createElement("td");
        time.textContent = formatDate(item.entry_timestamp);

        row.append(plate, type, status, time);
        table.append(row);
    });
}

// Refresh the entire dashboard.
async function loadDashboard() {
    if (!getToken()) {
        showMessage("Please log in through the GateWatch portal first.");
        return;
    }

    try {
        showMessage("Updating security dashboard...");

        await Promise.all([
            loadUnknown(),
            loadAlerts(),
            loadEntries()
        ]);

        showMessage("Dashboard updated successfully.");

    } catch (error) {
        showMessage(error.message);
    }
}

// Logout.
document.getElementById("logoutBtn").addEventListener("click", () => {
    sessionStorage.removeItem("gatewatch_token");

    localStorage.removeItem("access_token");
    localStorage.removeItem("token");
    localStorage.removeItem("gatewatch_token");

    window.location.href = "portal.html";
});

// Initial dashboard load.
loadDashboard();
