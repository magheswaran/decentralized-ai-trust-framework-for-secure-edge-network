// Dashboard JavaScript

let deviceChart = null;
let acceptanceChart = null;

// Initialize dashboard
document.addEventListener('DOMContentLoaded', () => {
    console.log('Dashboard initialized');
    refreshDashboard();
    setInterval(refreshDashboard, 2000); // Refresh every 2 seconds
});

function refreshDashboard() {
    fetchStats();
    fetchDevices();
    fetchLedger();
    fetchActivity();
    fetchMaliciousDevices();
    fetchHealth();
}

function fetchDevices() {
    fetch('/api/dashboard/devices')
        .then(response => response.json())
        .then(data => {
            updateConnectedDevices(data);
        })
        .catch(error => console.error('Error fetching connected devices:', error));
}

function updateConnectedDevices(data) {
    const count = data.count || 0;
    document.getElementById('connected-device-count').textContent = count;

    const tbody = document.getElementById('connected-devices-body');
    tbody.innerHTML = '';

    if (!data.devices || data.devices.length === 0) {
        const row = document.createElement('tr');
        row.innerHTML = '<td colspan="5" class="text-muted">No connected devices detected yet.</td>';
        tbody.appendChild(row);
        return;
    }

    data.devices.forEach(device => {
        const statusBadge = device.is_malicious
            ? '<span class="badge bg-danger">Malicious</span>'
            : '<span class="badge bg-success">Normal</span>';

        const row = document.createElement('tr');
        row.innerHTML = `
            <td><code>${device.device_id}</code></td>
            <td>${statusBadge}</td>
            <td>${device.accepted}</td>
            <td>${device.rejected}</td>
            <td>${device.last_seen ? new Date(device.last_seen).toLocaleTimeString() : '-'}</td>
        `;
        tbody.appendChild(row);
    });
}

function fetchStats() {
    fetch('/api/dashboard/stats')
        .then(response => response.json())
        .then(data => {
            updateStatsCards(data);
            updateCharts(data);
        })
        .catch(error => console.error('Error fetching stats:', error));
}

function updateStatsCards(data) {
    const systemStats = data.system_stats;
    
    document.getElementById('total-submissions').textContent = systemStats.total_submissions;
    document.getElementById('accepted-updates').textContent = systemStats.accepted_updates;
    document.getElementById('rejected-updates').textContent = systemStats.rejected_updates;
    document.getElementById('malicious-count').textContent = systemStats.malicious_devices_detected;
}

function updateCharts(data) {
    const chartData = data.chart_data;
    const devices = chartData.devices;
    const accepted = chartData.accepted;
    const rejected = chartData.rejected;
    
    // Device Updates Chart
    if (deviceChart) {
        deviceChart.destroy();
    }
    
    const ctx1 = document.getElementById('deviceChart').getContext('2d');
    deviceChart = new Chart(ctx1, {
        type: 'bar',
        data: {
            labels: devices,
            datasets: [
                {
                    label: 'Accepted',
                    data: accepted,
                    backgroundColor: '#28a745',
                    borderRadius: 4
                },
                {
                    label: 'Rejected',
                    data: rejected,
                    backgroundColor: '#dc3545',
                    borderRadius: 4
                }
            ]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
    
    // Acceptance Rate Pie Chart
    if (acceptanceChart) {
        acceptanceChart.destroy();
    }
    
    const totalAccepted = accepted.reduce((a, b) => a + b, 0);
    const totalRejected = rejected.reduce((a, b) => a + b, 0);
    
    const ctx2 = document.getElementById('acceptanceChart').getContext('2d');
    acceptanceChart = new Chart(ctx2, {
        type: 'doughnut',
        data: {
            labels: ['Accepted', 'Rejected'],
            datasets: [{
                data: [totalAccepted, totalRejected],
                backgroundColor: ['#28a745', '#dc3545'],
                borderColor: '#fff',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

function fetchLedger() {
    fetch('/api/dashboard/ledger')
        .then(response => response.json())
        .then(data => {
            updateLedgerTable(data.entries);
        })
        .catch(error => console.error('Error fetching ledger:', error));
}

function updateLedgerTable(entries) {
    const tbody = document.getElementById('ledger-body');
    tbody.innerHTML = '';
    
    // Show last 10 entries
    const recent = entries.slice(-10).reverse();
    
    recent.forEach(entry => {
        const row = document.createElement('tr');
        const statusBadge = entry.verification_status === 'accepted' 
            ? '<span class="badge bg-success">✓ Accepted</span>' 
            : '<span class="badge bg-danger">✗ Rejected</span>';
        
        row.innerHTML = `
            <td><code>${entry.device_id}</code></td>
            <td><code style="font-size: 0.85rem">${entry.update_hash.substring(0, 16)}...</code></td>
            <td>${statusBadge}</td>
            <td><small class="text-muted">${new Date(entry.timestamp).toLocaleTimeString()}</small></td>
        `;
        tbody.appendChild(row);
    });
}

function fetchActivity() {
    fetch('/api/dashboard/activity')
        .then(response => response.json())
        .then(data => {
            updateActivityLog(data.activities);
        })
        .catch(error => console.error('Error fetching activity:', error));
}

function updateActivityLog(activities) {
    const log = document.getElementById('activity-log');
    
    if (!activities || activities.length === 0) {
        log.innerHTML = '<p class="text-muted">No recent activity</p>';
        return;
    }
    
    log.innerHTML = activities.map(activity => {
        const time = new Date(activity.timestamp).toLocaleTimeString();
        const icon = getActivityIcon(activity.type);
        const message = getActivityMessage(activity.type, activity.device_id, activity.details);
        
        return `
            <div class="activity-item">
                <span>${icon} </span>
                <span><strong>${message}</strong></span>
                <span class="activity-timestamp float-end">${time}</span>
            </div>
        `;
    }).join('');
}

function getActivityIcon(type) {
    const icons = {
        'submission': '📤',
        'accepted': '✅',
        'rejected': '❌',
        'verification_failure': '⚠️',
        'malicious_device': '🚨'
    };
    return icons[type] || '📋';
}

function getActivityMessage(type, deviceId, details) {
    const messages = {
        'submission': `Device ${deviceId} submitted update`,
        'accepted': `Update from ${deviceId} accepted`,
        'rejected': `Update from ${deviceId} rejected`,
        'verification_failure': `Verification failed for ${deviceId}`,
        'malicious_device': `Device ${deviceId} marked as MALICIOUS`
    };
    return messages[type] || `Activity from ${deviceId}`;
}

function fetchMaliciousDevices() {
    fetch('/api/dashboard/malicious')
        .then(response => response.json())
        .then(data => {
            updateMaliciousDevices(data);
        })
        .catch(error => console.error('Error fetching malicious devices:', error));
}

function updateMaliciousDevices(data) {
    const section = document.getElementById('malicious-section');
    const list = document.getElementById('malicious-list');
    
    if (data.count === 0) {
        section.style.display = 'none';
        return;
    }
    
    section.style.display = 'block';
    
    let html = '<div class="row">';
    data.malicious_devices.forEach(device => {
        html += `
            <div class="col-md-6 mb-3">
                <div class="card border-danger">
                    <div class="card-body">
                        <p class="card-text">
                            <strong>${device.device_id}</strong><br>
                            Submissions: ${device.submissions} | 
                            Accepted: ${device.accepted} | 
                            Rejected: ${device.rejected}
                        </p>
                    </div>
                </div>
            </div>
        `;
    });
    html += '</div>';
    
    list.innerHTML = html;
}

function fetchHealth() {
    fetch('/api/dashboard/health')
        .then(response => response.json())
        .then(data => {
            const status = data.ledger_integrity ? '✓ Valid' : '✗ Compromised';
            const badge = data.ledger_integrity ? 'bg-success' : 'bg-danger';
            
            document.getElementById('ledger-status').innerHTML = status;
            document.getElementById('ledger-status').className = `badge ${badge}`;
            document.getElementById('last-update').textContent = new Date(data.timestamp).toLocaleTimeString();
        })
        .catch(error => console.error('Error fetching health:', error));
}
