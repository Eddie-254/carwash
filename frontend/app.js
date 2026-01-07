/**
 * Car Wash Management System - Frontend JavaScript
 * Handles UI interactions and API communication
 */

const API_BASE_URL = 'http://localhost:5000/api';

// State management
let currentJob = null;
let services = [];
let staff = [];
let selectedServices = [];
let selectedStaff = [];

// ============================================
// INITIALIZATION
// ============================================

document.addEventListener('DOMContentLoaded', () => {
    loadServices();
    loadStaff();
    loadActiveJobs();
    loadTodayStats();

    // Refresh active jobs every 10 seconds
    setInterval(loadActiveJobs, 10000);
    setInterval(loadTodayStats, 30000);
});

// ============================================
// VIEW NAVIGATION
// ============================================

function showView(viewId) {
    document.querySelectorAll('.view').forEach(view => {
        view.classList.remove('active');
    });
    document.getElementById(viewId).classList.add('active');
}

function showBayView() {
    showView('bayView');
    loadActiveJobs();
}

function showCheckIn() {
    showView('checkInView');
    resetCheckInForm();
}

function showPaymentView(job) {
    currentJob = job;
    showView('paymentView');

    // Update payment display
    document.getElementById('paymentVehicle').textContent = job.vehicle.plate_number;
    document.getElementById('paymentAmount').textContent = `KES ${job.final_amount_due.toFixed(2)}`;

    // Update paid/remaining if partial payment
    if (job.amount_paid > 0) {
        const remaining = job.final_amount_due - job.amount_paid;
        document.getElementById('amountPaidDisplay').style.display = 'block';
        document.getElementById('amountPaid').textContent = `KES ${job.amount_paid.toFixed(2)}`;
        document.getElementById('remainingDisplay').style.display = 'block';
        document.getElementById('remainingAmount').textContent = `KES ${remaining.toFixed(2)}`;
    } else {
        document.getElementById('amountPaidDisplay').style.display = 'none';
        document.getElementById('remainingDisplay').style.display = 'none';
    }

    // Reset payment UI
    document.getElementById('mpesaStatus').style.display = 'none';
    document.getElementById('cashForm').style.display = 'none';
    document.getElementById('paymentSuccess').style.display = 'none';
}

function showReports() {
    showView('reportsView');
    loadDailyReport();
}

function showCustomers() {
    showView('customersView');
    loadAllCustomers();
}

// ============================================
// CUSTOMER MANAGEMENT
// ============================================

let allCustomers = [];

async function loadAllCustomers() {
    try {
        const response = await fetch(`${API_BASE_URL}/customers/search?q=`);
        allCustomers = await response.json();
        renderCustomers(allCustomers);
        updateCustomerStats(allCustomers);
    } catch (error) {
        console.error('Error loading customers:', error);
    }
}

function searchAllCustomers() {
    const query = document.getElementById('customerSearch').value.toLowerCase();

    if (!query) {
        renderCustomers(allCustomers);
        return;
    }

    const filtered = allCustomers.filter(c =>
        c.phone_number.toLowerCase().includes(query) ||
        (c.full_name && c.full_name.toLowerCase().includes(query))
    );

    renderCustomers(filtered);
}

function renderCustomers(customers) {
    const list = document.getElementById('customersList');

    if (customers.length === 0) {
        list.innerHTML = '<p style="color: var(--text-secondary); text-align: center; padding: 2rem;">No customers found</p>';
        return;
    }

    list.innerHTML = `
        <div class="customers-table">
            <div class="table-header">
                <div class="table-cell">Customer</div>
                <div class="table-cell">Phone Number</div>
                <div class="table-cell">Loyalty Points</div>
                <div class="table-cell">Total Visits</div>
                <div class="table-cell">Total Spent</div>
            </div>
            ${customers.map(customer => `
                <div class="table-row">
                    <div class="table-cell">
                        <div class="customer-name-cell">${customer.full_name || 'No Name'}</div>
                    </div>
                    <div class="table-cell">
                        <div class="phone-cell">${customer.phone_number}</div>
                    </div>
                    <div class="table-cell">
                        <div class="points-cell">${customer.loyalty_points}</div>
                    </div>
                    <div class="table-cell">
                        <div class="visits-cell">${customer.total_visits}</div>
                    </div>
                    <div class="table-cell">
                        <div class="amount-cell">KES ${customer.total_spent.toFixed(0)}</div>
                    </div>
                </div>
            `).join('')}
        </div>
    `;
}

function updateCustomerStats(customers) {
    document.getElementById('totalCustomers').textContent = customers.length;

    // Count active customers (visited in last 30 days)
    const thirtyDaysAgo = new Date();
    thirtyDaysAgo.setDate(thirtyDaysAgo.getDate() - 30);

    // For now, just show total (would need last_visit_date in backend)
    document.getElementById('activeCustomers').textContent = customers.length;
}

// ============================================
// DATA LOADING
// ============================================

async function loadServices() {
    try {
        const response = await fetch(`${API_BASE_URL}/services`);
        services = await response.json();
        renderServices();
    } catch (error) {
        console.error('Error loading services:', error);
    }
}

async function loadStaff() {
    try {
        const response = await fetch(`${API_BASE_URL}/staff`);
        staff = await response.json();
        renderStaff();
    } catch (error) {
        console.error('Error loading staff:', error);
    }
}

async function loadActiveJobs() {
    try {
        const response = await fetch(`${API_BASE_URL}/jobs?status=QUEUED,WASHING,PAYMENT_PENDING`);
        const jobs = await response.json();

        const activeJobs = jobs.filter(j => j.status !== 'COMPLETED');
        const completedJobs = jobs.filter(j => j.status === 'COMPLETED');

        renderActiveJobs(activeJobs);
        renderCompletedJobs(completedJobs);

        // Update queue count
        document.getElementById('queueCount').textContent = activeJobs.length;
    } catch (error) {
        console.error('Error loading jobs:', error);
    }
}

async function loadTodayStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/reports/daily`);
        const report = await response.json();

        document.getElementById('todayRevenue').textContent = `KES ${report.total_revenue.toFixed(0)}`;
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

async function loadDailyReport() {
    try {
        const response = await fetch(`${API_BASE_URL}/reports/daily`);
        const report = await response.json();

        document.getElementById('reportRevenue').textContent = `KES ${report.total_revenue.toFixed(2)}`;
        document.getElementById('reportJobs').textContent = report.completed_jobs;
        document.getElementById('reportMpesa').textContent = `KES ${report.mpesa_revenue.toFixed(2)}`;
        document.getElementById('reportCash').textContent = `KES ${report.cash_revenue.toFixed(2)}`;
    } catch (error) {
        console.error('Error loading report:', error);
    }
}

// ============================================
// RENDERING
// ============================================

function renderServices() {
    const grid = document.getElementById('serviceGrid');
    grid.innerHTML = services.map(service => `
        <div class="service-tile" onclick="toggleService(${service.service_id})">
            <div class="service-name">${service.service_name}</div>
            <div class="service-price">KES ${service.base_price}</div>
        </div>
    `).join('');
}

function renderStaff() {
    const grid = document.getElementById('staffGrid');
    grid.innerHTML = staff.map(s => `
        <div>
            <input type="checkbox" id="staff-${s.staff_id}" class="staff-checkbox" 
                   onchange="toggleStaff(${s.staff_id})">
            <label for="staff-${s.staff_id}" class="staff-label">${s.name}</label>
        </div>
    `).join('');
}

function renderActiveJobs(jobs) {
    const grid = document.getElementById('activeJobs');

    if (jobs.length === 0) {
        grid.innerHTML = '<p style="color: var(--text-secondary); text-align: center; padding: 2rem;">No active jobs</p>';
        return;
    }

    grid.innerHTML = jobs.map(job => {
        const elapsed = getElapsedTime(job.check_in_time);
        const statusClass = job.status.toLowerCase().replace('_', '-');

        return `
            <div class="job-card status-${statusClass}">
                <div class="job-header">
                    <div class="job-plate">${job.vehicle.plate_number}</div>
                    <div class="job-timer">${elapsed}</div>
                </div>
                <div class="job-details">
                    <div class="job-detail-row">
                        <span class="job-detail-label">Service:</span>
                        <span class="job-detail-value">${job.items.map(i => i.service_name).join(', ')}</span>
                    </div>
                    <div class="job-detail-row">
                        <span class="job-detail-label">Amount:</span>
                        <span class="job-detail-value">KES ${job.final_amount_due.toFixed(2)}</span>
                    </div>
                    <div class="job-detail-row">
                        <span class="job-detail-label">Status:</span>
                        <span class="job-status ${statusClass}">${job.status.replace('_', ' ')}</span>
                    </div>
                </div>
                <div class="job-actions">
                    ${getJobActions(job)}
                </div>
            </div>
        `;
    }).join('');
}

function renderCompletedJobs(jobs) {
    const list = document.getElementById('completedJobs');

    if (jobs.length === 0) {
        list.innerHTML = '<p style="color: var(--text-secondary); text-align: center; padding: 2rem;">No completed jobs today</p>';
        return;
    }

    list.innerHTML = jobs.slice(0, 10).map(job => `
        <div class="job-list-item">
            <div class="job-list-info">
                <div class="job-list-plate">${job.vehicle.plate_number}</div>
                <div>${job.items.map(i => i.service_name).join(', ')}</div>
            </div>
            <div class="job-list-amount">KES ${job.amount_paid.toFixed(2)}</div>
        </div>
    `).join('');
}

function getJobActions(job) {
    switch (job.status) {
        case 'QUEUED':
            return `<button class="job-btn job-btn-primary" onclick="startWash(${job.job_id})">START WASH</button>`;
        case 'WASHING':
            return `<button class="job-btn job-btn-success" onclick="markWashComplete(${job.job_id})">MARK WASH DONE</button>`;
        case 'PAYMENT_PENDING':
            return `<button class="job-btn job-btn-success" onclick="loadJobAndShowPayment(${job.job_id})">COLLECT PAYMENT</button>`;
        default:
            return '';
    }
}

function getElapsedTime(checkInTime) {
    const now = new Date();
    const start = new Date(checkInTime);
    const diff = Math.floor((now - start) / 1000 / 60); // minutes

    const hours = Math.floor(diff / 60);
    const minutes = diff % 60;

    if (hours > 0) {
        return `${hours}h ${minutes}m`;
    }
    return `${minutes}m`;
}

// ============================================
// CHECK-IN FLOW
// ============================================

function resetCheckInForm() {
    document.getElementById('plateNumber').value = '';
    document.getElementById('customerPhone').value = '';
    document.getElementById('vehicleInfo').innerHTML = '';
    document.getElementById('customerInfo').innerHTML = '';
    selectedServices = [];
    selectedStaff = [];
    updateServiceSelection();
    updateStaffSelection();
    updateTotal();
}

let vehicleSearchTimeout;
async function searchVehicle() {
    clearTimeout(vehicleSearchTimeout);

    const plate = document.getElementById('plateNumber').value.trim();
    if (plate.length < 3) {
        document.getElementById('vehicleInfo').classList.remove('show');
        return;
    }

    vehicleSearchTimeout = setTimeout(async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/vehicles/search?plate=${plate}`);
            const infoBox = document.getElementById('vehicleInfo');

            if (response.ok) {
                const vehicle = await response.json();
                infoBox.className = 'info-box show success';
                infoBox.innerHTML = `
                    <strong>Found:</strong> ${vehicle.model || 'Unknown model'}<br>
                    <strong>Owner:</strong> ${vehicle.customer?.full_name || 'Unknown'} 
                    (${vehicle.customer?.phone_number || 'No phone'})
                `;

                // Auto-fill customer phone
                if (vehicle.customer?.phone_number) {
                    document.getElementById('customerPhone').value = vehicle.customer.phone_number;
                }
            } else {
                infoBox.className = 'info-box show warning';
                infoBox.innerHTML = '<strong>New vehicle</strong> - will be registered';
            }
        } catch (error) {
            console.error('Error searching vehicle:', error);
        }
    }, 500);
}

let customerSearchTimeout;
async function searchCustomer() {
    clearTimeout(customerSearchTimeout);

    const phone = document.getElementById('customerPhone').value.trim();
    if (phone.length < 10) {
        document.getElementById('customerInfo').classList.remove('show');
        return;
    }

    customerSearchTimeout = setTimeout(async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/customers/search?q=${phone}`);
            const customers = await response.json();
            const infoBox = document.getElementById('customerInfo');

            if (customers.length > 0) {
                const customer = customers[0];
                infoBox.className = 'info-box show success';
                infoBox.innerHTML = `
                    <strong>${customer.full_name || 'Customer'}</strong><br>
                    Loyalty Points: ${customer.loyalty_points} | 
                    Total Visits: ${customer.total_visits}
                `;
            } else {
                infoBox.className = 'info-box show warning';
                infoBox.innerHTML = '<strong>New customer</strong> - will be registered';
            }
        } catch (error) {
            console.error('Error searching customer:', error);
        }
    }, 500);
}

function toggleService(serviceId) {
    const index = selectedServices.indexOf(serviceId);
    if (index > -1) {
        selectedServices.splice(index, 1);
    } else {
        selectedServices.push(serviceId);
    }
    updateServiceSelection();
    updateTotal();
}

function updateServiceSelection() {
    document.querySelectorAll('.service-tile').forEach((tile, index) => {
        const serviceId = services[index].service_id;
        if (selectedServices.includes(serviceId)) {
            tile.classList.add('selected');
        } else {
            tile.classList.remove('selected');
        }
    });
}

function toggleStaff(staffId) {
    const index = selectedStaff.indexOf(staffId);
    if (index > -1) {
        selectedStaff.splice(index, 1);
    } else {
        selectedStaff.push(staffId);
    }
}

function updateStaffSelection() {
    staff.forEach(s => {
        const checkbox = document.getElementById(`staff-${s.staff_id}`);
        if (checkbox) {
            checkbox.checked = selectedStaff.includes(s.staff_id);
        }
    });
}

function updateTotal() {
    const total = selectedServices.reduce((sum, serviceId) => {
        const service = services.find(s => s.service_id === serviceId);
        return sum + (service ? service.base_price : 0);
    }, 0);

    document.getElementById('totalAmount').textContent = `KES ${total.toFixed(2)}`;
}

async function createJob() {
    const plate = document.getElementById('plateNumber').value.trim().toUpperCase();
    const phone = document.getElementById('customerPhone').value.trim();

    if (!plate || !phone) {
        alert('Please enter registration number and customer phone');
        return;
    }

    if (selectedServices.length === 0) {
        alert('Please select at least one service');
        return;
    }

    try {
        // Create/get customer
        let customer;
        const customerSearch = await fetch(`${API_BASE_URL}/customers/search?q=${phone}`);
        const customers = await customerSearch.json();

        if (customers.length > 0) {
            customer = customers[0];
        } else {
            const customerResponse = await fetch(`${API_BASE_URL}/customers`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ phone_number: phone })
            });
            customer = await customerResponse.json();
        }

        // Create/get vehicle
        let vehicle;
        const vehicleSearch = await fetch(`${API_BASE_URL}/vehicles/search?plate=${plate}`);

        if (vehicleSearch.ok) {
            vehicle = await vehicleSearch.json();
        } else {
            const vehicleResponse = await fetch(`${API_BASE_URL}/vehicles`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    plate_number: plate,
                    customer_id: customer.customer_id
                })
            });
            vehicle = await vehicleResponse.json();
        }

        // Create job
        const jobResponse = await fetch(`${API_BASE_URL}/jobs`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                vehicle_id: vehicle.vehicle_id,
                customer_id: customer.customer_id,
                service_ids: selectedServices,
                staff_ids: selectedStaff
            })
        });

        if (jobResponse.ok) {
            alert('Job created successfully!');
            showBayView();
        } else {
            const error = await jobResponse.json();
            alert(`Error: ${error.error}`);
        }
    } catch (error) {
        console.error('Error creating job:', error);
        alert('Failed to create job');
    }
}

// ============================================
// JOB STATUS UPDATES
// ============================================

async function startWash(jobId) {
    try {
        await fetch(`${API_BASE_URL}/jobs/${jobId}/status`, {
            method: 'PATCH',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status: 'WASHING' })
        });
        loadActiveJobs();
    } catch (error) {
        console.error('Error starting wash:', error);
    }
}

async function markWashComplete(jobId) {
    try {
        await fetch(`${API_BASE_URL}/jobs/${jobId}/status`, {
            method: 'PATCH',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status: 'PAYMENT_PENDING' })
        });
        loadActiveJobs();
    } catch (error) {
        console.error('Error marking wash complete:', error);
    }
}

async function loadJobAndShowPayment(jobId) {
    try {
        const response = await fetch(`${API_BASE_URL}/jobs/${jobId}`);
        const job = await response.json();
        showPaymentView(job);
    } catch (error) {
        console.error('Error loading job:', error);
    }
}

// ============================================
// PAYMENT FLOW
// ============================================

async function initiateMpesaPayment() {
    if (!currentJob) return;

    const phone = currentJob.customer.phone_number;
    const remaining = currentJob.final_amount_due - currentJob.amount_paid;

    // Show loading state
    document.getElementById('mpesaStatus').style.display = 'block';
    document.getElementById('mpesaPhone').textContent = phone;

    try {
        const response = await fetch(`${API_BASE_URL}/mpesa/stk_push`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                job_id: currentJob.job_id,
                phone: phone,
                amount: remaining
            })
        });

        const result = await response.json();

        if (result.ResponseCode === '0') {
            // Start polling for payment status
            pollPaymentStatus(result.CheckoutRequestID);
        } else {
            alert(`M-Pesa error: ${result.ResponseDescription}`);
            document.getElementById('mpesaStatus').style.display = 'none';
        }
    } catch (error) {
        console.error('Error initiating M-Pesa:', error);
        alert('Failed to initiate M-Pesa payment');
        document.getElementById('mpesaStatus').style.display = 'none';
    }
}

async function pollPaymentStatus(checkoutRequestId) {
    const maxAttempts = 60; // 2 minutes (2 second intervals)
    let attempts = 0;

    const interval = setInterval(async () => {
        attempts++;

        try {
            const response = await fetch(`${API_BASE_URL}/mpesa/query/${checkoutRequestId}`);
            const status = await response.json();

            if (status.status === 'SUCCESS') {
                clearInterval(interval);
                showPaymentSuccess(status);
            } else if (status.status === 'FAILED') {
                clearInterval(interval);
                document.getElementById('mpesaStatus').style.display = 'none';
                alert(`Payment failed: ${status.result_desc}`);
            } else if (attempts >= maxAttempts) {
                clearInterval(interval);
                document.getElementById('mpesaStatus').style.display = 'none';
                alert('Payment timeout. Please try again or use manual payment.');
            }
        } catch (error) {
            console.error('Error polling payment status:', error);
        }
    }, 2000);
}

function showCashPayment() {
    document.getElementById('cashForm').style.display = 'block';
    const remaining = currentJob.final_amount_due - currentJob.amount_paid;
    document.getElementById('cashAmount').value = remaining.toFixed(2);
}

async function recordCashPayment() {
    const amount = parseFloat(document.getElementById('cashAmount').value);
    const mpesaCode = document.getElementById('mpesaCode').value.trim();

    if (!amount || amount <= 0) {
        alert('Please enter a valid amount');
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/jobs/${currentJob.job_id}/payment`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                amount: amount,
                payment_method: mpesaCode ? 'MPESA' : 'CASH',
                mpesa_receipt_number: mpesaCode || null
            })
        });

        if (response.ok) {
            const updatedJob = await response.json();

            if (updatedJob.status === 'COMPLETED') {
                showPaymentSuccess({ result_desc: 'Cash payment recorded' });
            } else {
                alert('Partial payment recorded');
                showBayView();
            }
        } else {
            alert('Failed to record payment');
        }
    } catch (error) {
        console.error('Error recording payment:', error);
        alert('Failed to record payment');
    }
}

function showPaymentSuccess(paymentInfo) {
    document.getElementById('mpesaStatus').style.display = 'none';
    document.getElementById('cashForm').style.display = 'none';
    document.getElementById('paymentSuccess').style.display = 'block';

    const receiptText = paymentInfo.result_desc || 'Payment completed successfully';
    document.getElementById('receiptNumber').textContent = receiptText;

    // Refresh jobs in background
    loadActiveJobs();
    loadTodayStats();
}
