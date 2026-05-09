let energyChartInstance = null;
let repairChartInstance = null;
let refreshInterval = null;

function switchTab(tabId) {
    document.querySelectorAll('.nav-links li').forEach(li => li.classList.remove('active'));
    event.currentTarget.classList.add('active');
    document.querySelectorAll('.tab-pane').forEach(pane => pane.classList.remove('active'));
    document.getElementById('tab-' + tabId).classList.add('active');
}

function showToast(message, icon = 'bx-check-circle') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.innerHTML = `<i class='bx ${icon}' style="font-size: 20px;"></i> ${message}`;
    container.appendChild(toast);
    setTimeout(() => {
        if(container.contains(toast)) container.removeChild(toast);
    }, 3000);
}

function openModal(id) { document.getElementById(id).style.display = 'block'; }
function closeModal(id) { document.getElementById(id).style.display = 'none'; }

// Init Charts
function initCharts() {
    const ctx1 = document.getElementById('energyChart').getContext('2d');
    energyChartInstance = new Chart(ctx1, {
        type: 'line',
        data: {
            labels: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
            datasets: [{
                label: '全厂耗电量 (kWh)',
                data: [1200, 1900, 1500, 1600, 2200, 1300, 1100],
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.2)',
                tension: 0.4,
                fill: true
            }]
        },
        options: { responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } }
    });

    const ctx2 = document.getElementById('repairChart').getContext('2d');
    repairChartInstance = new Chart(ctx2, {
        type: 'doughnut',
        data: {
            labels: ['机械故障', '电气故障', '软件异常', '例行维保'],
            datasets: [{
                data: [45, 25, 10, 20],
                backgroundColor: ['#ef4444', '#f59e0b', '#3b82f6', '#10b981'],
                borderWidth: 0
            }]
        },
        options: { responsive: true, cutout: '75%', plugins: { legend: { position: 'right', labels: { color: '#f8fafc' } } } }
    });
}

// Fetch Data
async function fetchData(silent = false) {
    try {
        // 1. Dashboard
        const statsRes = await fetch('/api/dashboard');
        const stats = await statsRes.json();
        document.getElementById('stat-eq').innerText = stats.total_equipment;
        document.getElementById('stat-emp').innerText = stats.total_employees;
        document.getElementById('stat-rep').innerText = stats.pending_repairs;
        document.getElementById('stat-alert').innerText = stats.active_alerts;

        // 2. Employees
        const empRes = await fetch('/api/employees');
        const employees = await empRes.json();
        document.querySelector('#employees-table tbody').innerHTML = employees.map(e => `
            <tr>
                <td style="font-family: monospace; color: var(--accent);">${e.emp_no}</td>
                <td><strong>${e.name}</strong></td>
                <td>${e.dept_name}</td>
                <td>${e.position}</td>
                <td>${e.phone}</td>
                <td><button class="btn" style="padding: 5px 10px; background: rgba(255,255,255,0.1); color: white;"><i class='bx bx-edit'></i></button></td>
            </tr>
        `).join('');

        // 3. Equipment
        const eqRes = await fetch('/api/equipment');
        const equipment = await eqRes.json();
        document.querySelector('#equipment-table tbody').innerHTML = equipment.map(e => `
            <tr>
                <td style="font-weight: 600;">${e.code}</td>
                <td>${e.name}</td>
                <td><i class='bx bx-map'></i> ${e.location}</td>
                <td><span class="badge ${getBadgeClass(e.status)}">${e.status}</span></td>
                <td>${e.manager || '待分配'}</td>
            </tr>
        `).join('');

        // 4. Repairs
        const repRes = await fetch('/api/repairs');
        const repairs = await repRes.json();
        document.querySelector('#repairs-table tbody').innerHTML = repairs.map(r => `
            <tr>
                <td>WO-${r.id.toString().padStart(4, '0')}</td>
                <td>${r.equipment_name}</td>
                <td>${r.description}</td>
                <td>${r.reporter}</td>
                <td><span class="badge ${getBadgeClass(r.status)}">${r.status}</span></td>
                <td><span style="color: ${r.priority==='高'?'var(--danger)':(r.priority==='中'?'var(--warning)':'var(--success)')}">${r.priority}</span></td>
            </tr>
        `).join('');

        // 5. Energy
        const engRes = await fetch('/api/energy');
        const energyData = await engRes.json();
        
        // Sum up totals
        let totalElec = 0, totalWater = 0, totalGas = 0;
        energyData.forEach(e => {
            totalElec += e.electricity_kwh;
            totalWater += e.water_ton;
            totalGas += e.gas_m3;
        });
        document.getElementById('energy-elec').innerText = isNaN(totalElec) ? 0 : totalElec.toFixed(1);
        document.getElementById('energy-water').innerText = isNaN(totalWater) ? 0 : totalWater.toFixed(1);
        document.getElementById('energy-gas').innerText = isNaN(totalGas) ? 0 : totalGas.toFixed(1);

        document.querySelector('#energy-table tbody').innerHTML = energyData.slice(0, 15).map(e => `
            <tr>
                <td>${e.date}</td>
                <td><i class='bx bx-map pin-icon'></i> ${e.area}</td>
                <td style="color: var(--accent); font-weight: 600;">${e.electricity_kwh.toFixed(1)}</td>
                <td style="color: var(--warning); font-weight: 600;">${e.water_ton.toFixed(1)}</td>
                <td style="color: var(--danger); font-weight: 600;">${e.gas_m3.toFixed(1)}</td>
            </tr>
        `).join('');

        if(!silent) showToast('数据流同步已完成');

    } catch (e) {
        console.error("Data Fetch Error:", e);
    }
}

function getBadgeClass(status) {
    if (status.includes("正常") || status.includes("完成")) return "badge-normal";
    if (status.includes("维保") || status.includes("中")) return "badge-warning";
    return "badge-danger";
}

// Form Handlers
document.getElementById('employeeForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = {
        name: document.getElementById('empName').value,
        emp_no: document.getElementById('empNo').value,
        department_id: parseInt(document.getElementById('empDept').value),
        position: document.getElementById('empPos').value,
        phone: "手动录入"
    };

    try {
        await fetch('/api/employees', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        showToast('员工录入成功', 'bx-check');
        closeModal('employeeModal');
        e.target.reset();
        fetchData(true);
    } catch(err) {
        showToast('接口调用失败', 'bx-error-circle');
    }
});

// Auto refresh logic
document.getElementById('autoRefreshToggle').addEventListener('change', (e) => {
    if(e.target.checked) {
        refreshInterval = setInterval(() => fetchData(true), 3000);
        showToast('实时数据流已开启', 'bx-play-circle');
    } else {
        clearInterval(refreshInterval);
        showToast('实时数据流已暂停', 'bx-pause-circle');
    }
});

// Boot
window.onload = () => {
    initCharts();
    fetchData(true);
    refreshInterval = setInterval(() => fetchData(true), 3000);
};
