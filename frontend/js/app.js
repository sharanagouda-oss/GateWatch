
// ============================================
// GATEWATCH - COMPLETE FRONTEND JAVASCRIPT
// Backend: FastAPI | Database: PostgreSQL
// ============================================

const API_URL = "http://127.0.0.1:8000";

const $ = (id) => document.getElementById(id);

// ============================================
// NOTIFICATIONS
// ============================================

function notify(message) {
    const toast = $("toast");
    if (!toast) return;

    toast.textContent = message;
    toast.classList.add("show");

    setTimeout(() => toast.classList.remove("show"), 3000);
}

function showMessage(id, message, isError = false) {
    const element = $(id);
    if (!element) return;

    element.textContent = message;
    element.classList.toggle("error", isError);
}

// ============================================
// TABLE HELPERS
// ============================================

function addCell(row, value) {
    const cell = document.createElement("td");
    cell.textContent = value ?? "-";
    row.appendChild(cell);
}

function setEmptyRow(id, columns, message) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");

    cell.colSpan = columns;
    cell.className = "empty-table";
    cell.textContent = message;

    row.appendChild(cell);
    $(id).replaceChildren(row);
}

// ============================================
// LOAD RESIDENTS
// ============================================

async function loadResidents() {
    const response = await fetch(`${API_URL}/api/residents`);

    if (!response.ok) {
        throw new Error("Could not load residents");
    }

    const residents = await response.json();

    const table = $("residentTable");
    const select = $("residentSelect");

    table.replaceChildren();
    select.replaceChildren(new Option("Select resident", ""));

    if (residents.length === 0) {
        setEmptyRow(
            "residentTable",
            4,
            "No residents registered yet."
        );
    }

    residents.forEach(resident => {
        const row = document.createElement("tr");

        addCell(row, resident.resident_id);
        addCell(row, resident.name);
        addCell(row, resident.flat_number);
        addCell(row, resident.phone_number);

        table.appendChild(row);

        select.add(
            new Option(
                `${resident.name} — ${resident.flat_number}`,
                resident.resident_id
            )
        );
    });

    $("residentCount").textContent = residents.length;

    return residents;
}

// ============================================
// LOAD VEHICLES
// ============================================

async function loadVehicles() {
    const response = await fetch(`${API_URL}/api/vehicles`);

    if (!response.ok) {
        throw new Error("Could not load vehicles");
    }

    const vehicles = await response.json();

    const table = $("vehicleTable");
    table.replaceChildren();

    if (vehicles.length === 0) {
        setEmptyRow(
            "vehicleTable",
            4,
            "No vehicles registered yet."
        );
    }

    vehicles.forEach(vehicle => {
        const row = document.createElement("tr");

        addCell(row, vehicle.registration_number);
        addCell(row, vehicle.vehicle_type);
        addCell(row, vehicle.resident_id);

        addCell(
            row,
            [vehicle.manufacturer, vehicle.model]
                .filter(Boolean)
                .join(" ") || "-"
        );

        table.appendChild(row);
    });

    $("vehicleCount").textContent = vehicles.length;

    return vehicles;
}

// ============================================
// DASHBOARD STATISTICS
// ============================================

async function loadStats() {
    const response = await fetch(
        `${API_URL}/api/dashboard/stats`
    );

    if (!response.ok) {
        throw new Error("Could not load dashboard statistics");
    }

    const data = await response.json();

    $("residentCount").textContent = data.residents;
    $("vehicleCount").textContent = data.vehicles;
    $("entryCount").textContent = data.today_entries;
    $("unknownCount").textContent =
        `${data.unknown_vehicles} alerts`;

    return data;
}

// ============================================
// LOAD ALL WEBSITE DATA
// ============================================

async function loadAllData() {
    try {
        await Promise.all([
            loadResidents(),
            loadVehicles(),
            loadStats()
        ]);

        $("cameraStatus").textContent =
            "BACKEND CONNECTED · CAMERA PENDING";

        console.log("GateWatch database connected.");

    } catch (error) {
        console.error("GateWatch loading error:", error);

        $("cameraStatus").textContent =
            "BACKEND CONNECTION ERROR";

        notify(
            "Backend unavailable. Check whether FastAPI is running."
        );
    }
}

// ============================================
// REGISTER RESIDENT
// ============================================

$("residentForm").addEventListener("submit", async event => {
    event.preventDefault();

    const form = event.currentTarget;
    const button = form.querySelector("button[type=submit]");

    const data = Object.fromEntries(
        new FormData(form).entries()
    );

    button.disabled = true;

    showMessage(
        "residentMessage",
        "Saving resident..."
    );

    try {
        const response = await fetch(
            `${API_URL}/api/residents`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(data)
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Resident registration failed"
            );
        }

        form.reset();

        showMessage(
            "residentMessage",
            `Resident registered successfully! ID: ${result.resident_id}`
        );

        notify("Resident registered successfully!");

        await loadAllData();

    } catch (error) {
        showMessage(
            "residentMessage",
            error.message,
            true
        );
    } finally {
        button.disabled = false;
    }
});

// ============================================
// REGISTER VEHICLE
// ============================================

$("vehicleForm").addEventListener("submit", async event => {
    event.preventDefault();

    const form = event.currentTarget;
    const button = form.querySelector("button[type=submit]");

    const raw = Object.fromEntries(
        new FormData(form).entries()
    );

    const data = {
        resident_id: Number(raw.resident_id),
        registration_number:
            raw.registration_number.trim().toUpperCase(),
        vehicle_type: raw.vehicle_type,
        manufacturer: raw.manufacturer || null,
        model: raw.model || null,
        colour: raw.colour || null,
        vehicle_image: null
    };

    button.disabled = true;

    showMessage(
        "vehicleMessage",
        "Saving vehicle..."
    );

    try {
        const response = await fetch(
            `${API_URL}/api/vehicles`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(data)
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Vehicle registration failed"
            );
        }

        form.reset();

        showMessage(
            "vehicleMessage",
            `Vehicle registered successfully! ID: ${result.vehicle_id}`
        );

        notify("Vehicle registered successfully!");

        await loadAllData();

    } catch (error) {
        showMessage(
            "vehicleMessage",
            error.message,
            true
        );
    } finally {
        button.disabled = false;
    }
});

// ============================================
// GATEWATCH DATABASE CHATBOT
// ============================================

async function askGateWatch(question) {
    const q = question.toLowerCase().trim();

    $("assistantMessage").textContent =
        "Checking GateWatch database...";

    try {
        // RESIDENT COUNT
        if (
            q.includes("resident") &&
            (
                q.includes("how many") ||
                q.includes("count") ||
                q.includes("total")
            )
        ) {
            const response = await fetch(
                `${API_URL}/api/residents`
            );

            if (!response.ok) {
                throw new Error("Residents API unavailable");
            }

            const residents = await response.json();

            $("assistantMessage").textContent =
                `There are ${residents.length} registered residents in the apartment database.`;

            return;
        }

        // VEHICLE COUNT
        if (
            q.includes("vehicle") &&
            (
                q.includes("how many") ||
                q.includes("count") ||
                q.includes("total")
            )
        ) {
            const response = await fetch(
                `${API_URL}/api/vehicles`
            );

            if (!response.ok) {
                throw new Error("Vehicles API unavailable");
            }

            const vehicles = await response.json();

            $("assistantMessage").textContent =
                `There are ${vehicles.length} registered vehicles in the apartment database.`;

            return;
        }

        // RESIDENT DIRECTORY
        if (q.includes("resident")) {
            const response = await fetch(
                `${API_URL}/api/residents`
            );

            if (!response.ok) {
                throw new Error("Residents API unavailable");
            }

            const residents = await response.json();

            $("assistantMessage").textContent =
                residents.length > 0
                    ? "Registered residents: " +
                      residents.map(r =>
                          `${r.name}, Flat ${r.flat_number}`
                      ).join("; ")
                    : "No residents are registered yet.";

            return;
        }

        // VEHICLE DIRECTORY
        if (q.includes("vehicle")) {
            const response = await fetch(
                `${API_URL}/api/vehicles`
            );

            if (!response.ok) {
                throw new Error("Vehicles API unavailable");
            }

            const vehicles = await response.json();

            $("assistantMessage").textContent =
                vehicles.length > 0
                    ? "Registered vehicles: " +
                      vehicles.map(v =>
                          `${v.registration_number} (${v.vehicle_type})`
                      ).join("; ")
                    : "No vehicles are registered yet.";

            return;
        }

        // UNKNOWN VEHICLE ALERTS
        if (
            q.includes("unknown") ||
            q.includes("unidentified") ||
            q.includes("alert")
        ) {
            const response = await fetch(
                `${API_URL}/api/dashboard/stats`
            );

            if (!response.ok) {
                throw new Error("Dashboard API unavailable");
            }

            const data = await response.json();

            $("assistantMessage").textContent =
                `There are ${data.unknown_vehicles} pending unidentified vehicle alerts.`;

            return;
        }

        // ENTRY HISTORY
        if (
            q.includes("entry") ||
            q.includes("entries") ||
            q.includes("today")
        ) {
            const response = await fetch(
                `${API_URL}/api/dashboard/stats`
            );

            if (!response.ok) {
                throw new Error("Dashboard API unavailable");
            }

            const data = await response.json();

            $("assistantMessage").textContent =
                `There have been ${data.today_entries} vehicle entries today.`;

            return;
        }

        // FALLBACK
        $("assistantMessage").textContent =
            "I can currently answer questions about registered residents, registered vehicles, today's entries and unidentified vehicle alerts.";

    } catch (error) {
        console.error("Assistant error:", error);

        $("assistantMessage").textContent =
            "Sorry, I couldn't retrieve the information. Please check the backend connection.";
    }
}

// CHAT SEND BUTTON
$("assistantSend").addEventListener("click", () => {
    const input = $("assistantInput");
    const question = input.value.trim();

    if (!question) return;

    input.value = "";
    askGateWatch(question);
});

// SEND WITH ENTER KEY
$("assistantInput").addEventListener(
    "keydown",
    event => {
        if (event.key === "Enter") {
            $("assistantSend").click();
        }
    }
);

// ============================================
// ASSISTANT QUICK ACTIONS
// ============================================

document.querySelectorAll(
    ".assistant-options button"
).forEach(button => {
    button.addEventListener("click", () => {
        const type = button.dataset.message;

        const questions = {
            unknown: "Are there any unknown vehicles?",
            entries: "How many entries happened today?",
            residents: "Show all registered residents.",
            vehicles: "Show all registered vehicles."
        };

        askGateWatch(questions[type]);
    });
});

// ============================================
// INITIAL WEBSITE LOAD
// ============================================

loadAllData();

// Refresh dashboard every 10 seconds
setInterval(loadAllData, 10000);
