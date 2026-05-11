const API_URL = window.location.origin;
const WS_URL = `${window.location.protocol === 'https:' ? 'wss' : 'ws'}://${window.location.host}/ws`;
let ws = null;
let chartInstances = {};
let reconnectAttempts = 0;
const MAX_RECONNECT_ATTEMPTS = 10;

// State
let stats = {
    round: 0,
    devices: 0,
    accepted: 0,
    rejected: 0,
    pending: 0,
    inactive: 0,
    blocks: 0,
    banned: 0
};
let devices = {};

// DOM Elements
const statusIndicator = document.getElementById("connection-status");
const statRound = document.getElementById("stat-round");
const statDevices = document.getElementById("stat-devices");
const statAccepted = document.getElementById("stat-accepted");
const statRejected = document.getElementById("stat-rejected");
const statPending = document.getElementById("stat-pending");
const statInactive = document.getElementById("stat-inactive");
const statBlocks = document.getElementById("stat-blocks");
const statBanned = document.getElementById("stat-banned");
const devicesGrid = document.getElementById("devices-grid");
const connectedCount = document.getElementById("connected-count");
const logsContainer = document.getElementById("logs-container");

console.log("[Dashboard] Initializing...");

// Initialize Charts
function initCharts() {
    try {
        const distributionCtx = document.getElementById("distributionChart");
        const statusCtx = document.getElementById("statusChart");
        
        if (distributionCtx && !chartInstances.distribution) {
            chartInstances.distribution = new Chart(distributionCtx, {
                type: "line",
                data: {
                    labels: ["Round 0"],
                    datasets: [
                        {
                            label: "Accepted Updates",
                            data: [0],
                            borderColor: "#10b981",
                            backgroundColor: "rgba(16, 185, 129, 0.1)",
                            tension: 0.4,
                            fill: true
                        },
                        {
                            label: "Rejected Updates",
                            data: [0],
                            borderColor: "#ef4444",
                            backgroundColor: "rgba(239, 68, 68, 0.1)",
                            tension: 0.4,
                            fill: true
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { labels: { color: "#fff" } }
                    },
                    scales: {
                        y: { ticks: { color: "#999" }, grid: { color: "rgba(255,255,255,0.05)" } },
                        x: { ticks: { color: "#999" }, grid: { color: "rgba(255,255,255,0.05)" } }
                    }
                }
            });
            console.log("[Charts] Distribution chart initialized");
        }

        if (statusCtx && !chartInstances.status) {
            chartInstances.status = new Chart(statusCtx, {
                type: "doughnut",
                data: {
                    labels: ["Active", "Inactive", "Banned"],
                    datasets: [{
                        data: [0, 0, 0],
                        backgroundColor: ["#10b981", "#8b5cf6", "#ef4444"],
                        borderColor: "#0f172a",
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { labels: { color: "#fff", padding: 20 } }
                    }
                }
            });
            console.log("[Charts] Status chart initialized");
        }
    } catch (e) {
        console.error("[Charts] Error initializing charts:", e);
    }
}

// Fetch Initial Data
async function fetchInitialData() {
    try {
        console.log("[API] Fetching initial data from", API_URL);
        const response = await fetch(`${API_URL}/api/dashboard/overview`);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log("[API] Initial data received:", data);
        
        stats.round = data.round || 0;
        stats.devices = data.connected_devices || 0;
        stats.accepted = data.accepted_updates || 0;
        stats.rejected = data.rejected_updates || 0;
        stats.pending = data.pending_updates || 0;
        stats.inactive = data.inactive_devices || 0;
        stats.blocks = data.ledger_blocks || 0;
        stats.banned = 0;
        
        // Count banned devices
        if (data.devices) {
            data.devices.forEach(device => {
                devices[device.device_id] = {
                    trust: device.trust_score,
                    status: device.banned ? "Banned" : (device.inactive ? "Inactive" : "Active"),
                    active: !device.inactive && !device.banned,
                    banned: device.banned || false
                };
                if (device.banned) stats.banned++;
            });
        }
        
        updateUI();
        addLog("System", "✓ Dashboard initialized - Connected to API", "success");
        return true;
    } catch (e) {
        console.error("[API] Error fetching initial data:", e);
        addLog("System", "✗ Failed to load initial data: " + e.message, "alert");
        return false;
    }
}

// WebSocket Connection
function connectWebSocket() {
    if (ws && (ws.readyState === WebSocket.OPEN || ws.readyState === WebSocket.CONNECTING)) {
        console.log("[WebSocket] Already connected or connecting");
        return;
    }

    console.log("[WebSocket] Attempting connection to", WS_URL);
    
    try {
        ws = new WebSocket(WS_URL);

        ws.onopen = () => {
            console.log("[WebSocket] ✓ Connected successfully");
            statusIndicator.textContent = "✓ Connected to Server";
            statusIndicator.parentElement.className = "status-indicator flex items-center gap-2 px-4 py-2 bg-green-500/10 border border-green-500/20 rounded-full";
            statusIndicator.className = "text-green-400 font-medium";
            reconnectAttempts = 0;
            
            document.querySelector(".pulse").style.animation = "pulsing 1.5s infinite";
            addLog("System", "✓ WebSocket connected - Listening for events", "success");
        };

        ws.onerror = (error) => {
            console.error("[WebSocket] Error:", error);
            statusIndicator.textContent = "✗ Connection Error";
            statusIndicator.parentElement.className = "status-indicator flex items-center gap-2 px-4 py-2 bg-red-500/10 border border-red-500/20 rounded-full";
            statusIndicator.className = "text-red-400 font-medium";
            addLog("System", "✗ WebSocket error - Check server", "alert");
        };

        ws.onclose = () => {
            console.log("[WebSocket] Disconnected. Attempt", reconnectAttempts + 1, "of", MAX_RECONNECT_ATTEMPTS);
            statusIndicator.textContent = "⟳ Reconnecting...";
            statusIndicator.parentElement.className = "status-indicator flex items-center gap-2 px-4 py-2 bg-yellow-500/10 border border-yellow-500/20 rounded-full";
            statusIndicator.className = "text-yellow-400 font-medium";
            document.querySelector(".pulse").style.animation = "none";
            
            if (reconnectAttempts < MAX_RECONNECT_ATTEMPTS) {
                reconnectAttempts++;
                const delay = Math.min(1000 * Math.pow(1.5, reconnectAttempts), 10000);
                console.log("[WebSocket] Retrying in", delay / 1000, "seconds...");
                setTimeout(connectWebSocket, delay);
            } else {
                addLog("System", "✗ Max reconnection attempts reached", "alert");
            }
        };

        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                console.log("[WebSocket] Event received:", data.type);
                handleServerEvent(data);
            } catch (e) {
                console.error("[WebSocket] Error parsing message:", e);
            }
        };
    } catch (e) {
        console.error("[WebSocket] Connection failed:", e);
        addLog("System", "✗ WebSocket connection failed: " + e.message, "alert");
    }
}

// Handle Server Events
function handleServerEvent(data) {
    const type = data.type;
    
    switch (type) {
        case "device_registered":
            devices[data.device_id] = {
                trust: data.trust_score,
                status: "Active",
                active: true,
                banned: false
            };
            stats.devices = data.connected_devices || Object.keys(devices).filter(d => devices[d].active).length;
            stats.round = data.round || stats.round;
            addLog("📍 Registry", `Device ${formatId(data.device_id)} registered | Trust: ${(data.trust_score * 100).toFixed(0)}%`, "success");
            updateUI();
            break;

        case "update_accepted":
            stats.accepted++;
            stats.round = data.round || stats.round;
            if (!devices[data.device_id]) {
                devices[data.device_id] = { trust: data.new_trust_score, status: "Active", active: true, banned: false };
            } else {
                devices[data.device_id].trust = data.new_trust_score;
                devices[data.device_id].status = "Active";
                devices[data.device_id].active = true;
            }
            addLog("✓ Ledger", `Update from ${formatId(data.device_id)} accepted | Trust: ${(data.new_trust_score * 100).toFixed(0)}%`, "success");
            updateUI();
            break;

        case "attack_detected":
            stats.rejected++;
            stats.round = data.round || stats.round;
            if (!devices[data.device_id]) {
                devices[data.device_id] = { trust: data.new_trust_score || 0, status: "Banned", active: true, banned: true };
            } else {
                devices[data.device_id].trust = data.new_trust_score || devices[data.device_id].trust;
                devices[data.device_id].status = data.new_trust_score < 0.3 ? "Banned" : "Active";
                devices[data.device_id].banned = data.new_trust_score < 0.3;
                devices[data.device_id].active = data.new_trust_score >= 0.3;
            }
            if (devices[data.device_id].banned) stats.banned = Object.values(devices).filter(d => d.banned).length;
            addLog("🚨 Security", `[${data.attack_type}] from ${formatId(data.device_id)}! Trust penalized to ${(data.new_trust_score * 100).toFixed(0)}%`, "alert");
            updateUI();
            break;

        case "device_completed":
            if (!devices[data.device_id]) {
                devices[data.device_id] = { trust: 0, status: "Disconnected", active: false, banned: false };
            } else {
                devices[data.device_id].status = "Disconnected";
                devices[data.device_id].active = false;
            }
            stats.devices = data.connected_devices || Object.keys(devices).filter(d => devices[d].active).length;
            addLog("🔌 Device", `Device ${formatId(data.device_id)} completed and disconnected.`, "info");
            updateUI();
            break;

        case "global_model_updated":
            stats.round = data.round || stats.round;
            addLog("🔄 Training", `Round ${stats.round}: Aggregated ${data.participants || 0} devices | Model updated globally`, "info");
            updateUI();
            break;

        default:
            console.warn("[WebSocket] Unknown event type:", type);
    }
}

// Update UI
function updateUI() {
    // Update numeric stats
    statRound.textContent = stats.round;
    statDevices.textContent = stats.devices;
    statAccepted.textContent = stats.accepted;
    statRejected.textContent = stats.rejected;
    statPending.textContent = stats.pending;
    statInactive.textContent = stats.inactive;
    statBlocks.textContent = stats.blocks;
    statBanned.textContent = stats.banned;

    // Update device cards
    renderDeviceCards();

    // Update connected count badge
    connectedCount.textContent = `${stats.devices} active`;

    // Update charts
    updateCharts();
}

function renderDeviceCards() {
    const deviceList = Object.entries(devices);
    devicesGrid.innerHTML = "";

    if (deviceList.length === 0) {
        devicesGrid.innerHTML = `
            <div class="device-card">
                <div class="device-title text-gray-300">No devices connected</div>
                <div class="text-gray-400">Start a client to register and push updates.</div>
            </div>
        `;
        return;
    }

    deviceList.forEach(([id, device]) => {
        const trustPercent = Math.round((device.trust || 0) * 100);
        const statusClass = device.status === "Active" ? "active" : device.status === "Inactive" ? "inactive" : device.status === "Disconnected" ? "disconnected" : device.status === "Banned" ? "banned" : "inactive";
        const statusLabel = device.status || "Unknown";

        const card = document.createElement("div");
        card.className = "device-card";
        card.innerHTML = `
            <div class="device-title">${formatId(id)}</div>
            <div class="device-status ${statusClass}">${statusLabel}</div>
            <div class="device-details">
                <div class="device-detail">
                    <div class="detail-title">Trust</div>
                    <div class="detail-value">${trustPercent}%</div>
                </div>
                <div class="device-detail">
                    <div class="detail-title">Status</div>
                    <div class="detail-value">${statusLabel}</div>
                </div>
                <div class="device-detail">
                    <div class="detail-title">Active</div>
                    <div class="detail-value">${device.active ? 'Yes' : 'No'}</div>
                </div>
                <div class="device-detail">
                    <div class="detail-title">Banned</div>
                    <div class="detail-value">${device.banned ? 'Yes' : 'No'}</div>
                </div>
            </div>
        `;
        devicesGrid.appendChild(card);
    });
}

// Update Charts
function updateCharts() {
    if (chartInstances.distribution) {
        const chart = chartInstances.distribution;
        chart.data.labels = [`Round 0`, `Round ${stats.round}`];
        chart.data.datasets[0].data = [0, stats.accepted];
        chart.data.datasets[1].data = [0, stats.rejected];
        chart.update("none");
    }

    if (chartInstances.status) {
        const chart = chartInstances.status;
        const activeCount = Object.values(devices).filter(d => d.status === "Active").length;
        const inactiveCount = Object.values(devices).filter(d => d.status === "Inactive").length;
        const bannedCount = Object.values(devices).filter(d => d.status === "Banned").length;
        chart.data.datasets[0].data = [activeCount, inactiveCount, bannedCount];
        chart.update("none");
    }
}

// Add Log Entry
function addLog(module, message, type = "info") {
    const logEntry = document.createElement("div");
    const timeStr = new Date().toLocaleTimeString("en-US", { hour12: false });
    
    let bgClass = "bg-blue-500/10 border-blue-500/20";
    let textClass = "text-blue-300";
    if (type === "success") {
        bgClass = "bg-green-500/10 border-green-500/20";
        textClass = "text-green-300";
    } else if (type === "alert") {
        bgClass = "bg-red-500/10 border-red-500/20";
        textClass = "text-red-300";
    }
    
    logEntry.className = `p-3 border rounded mb-2 ${bgClass}`;
    logEntry.innerHTML = `
        <div class="text-xs text-gray-400 mb-1">[${timeStr}] ${module}</div>
        <div class="text-sm ${textClass} font-medium">${message}</div>
    `;
    
    logsContainer.prepend(logEntry);
    
    // Keep max 30 logs
    while (logsContainer.children.length > 30) {
        logsContainer.removeChild(logsContainer.lastChild);
    }
}

// Format Device ID
function formatId(id) {
    return `${id.substring(0, 8)}...`;
}

// Initialize Dashboard
console.log("[Dashboard] Starting initialization sequence...");

// Hide loaders when data loads
setTimeout(() => {
    const chartLoaders = document.querySelectorAll("[id$='Loader']");
    chartLoaders.forEach(loader => loader.style.display = "none");
}, 1000);

initCharts();
fetchInitialData().then(success => {
    if (success) {
        connectWebSocket();
    } else {
        addLog("System", "Retrying connection in 3 seconds...", "alert");
        setTimeout(() => connectWebSocket(), 3000);
    }
});

// Periodic data refresh (every 10 seconds as fallback)
setInterval(fetchInitialData, 10000);

console.log("[Dashboard] Initialization complete");
