async function jsonGet(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`GET ${url} failed`);
  return res.json();
}

function fmtMoney(n) {
  return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n);
}

async function loadKPIs() {
  const s = await jsonGet('/api/summary');

  if (document.getElementById('kpi-revenue'))
    document.getElementById('kpi-revenue').textContent = fmtMoney(s.total_revenue);

  if (document.getElementById('kpi-qty'))
    document.getElementById('kpi-qty').textContent = s.total_quantity.toLocaleString('en-IN');

  if (document.getElementById('kpi-products'))
    document.getElementById('kpi-products').textContent = s.unique_products;

  if (document.getElementById('kpi-stores'))
    document.getElementById('kpi-stores').textContent = s.unique_stores;
}

async function loadDailySalesChart() {
  if (!document.getElementById('salesChart')) return;

  const data = await jsonGet('/api/daily-sales');
  const ctx = document.getElementById('salesChart').getContext('2d');
  const labels = data.map(d => d.date);
  const values = data.map(d => d.value);
  new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{ label: 'Daily Revenue (₹)', data: values,borderColor: "rgba(0, 0, 255, 0.65)",
        backgroundColor: "rgba(0, 0, 255, 0.13)",
        fill: true, tension: 0.25 }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: true } },
      scales: {
        x: { ticks: { autoSkip: true, maxTicksLimit: 8 } },
        y: { beginAtZero: true }
      }
    }
  });
}

async function loadTopProductsChart() {
  if (!document.getElementById('topProductsChart')) return;

  const data = await jsonGet('/api/top-products');
  const ctx = document.getElementById('topProductsChart').getContext('2d');
  const labels = data.map(d => d.product_name || d.product_id);
  const revenue = data.map(d => d.revenue);
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{ label: 'Revenue', data: revenue }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: true } },
      scales: { y: { beginAtZero: true } }
    }
  });
}

function rowHTML(cols) {
  return `<tr>${cols.map(c => `<td>${c}</td>`).join('')}</tr>`;
}

async function loadInventoryTable() {
  if (!document.querySelector('#inventoryTable tbody')) return;

  const rows = await jsonGet('/api/inventory');
  const tbody = document.querySelector('#inventoryTable tbody');
  tbody.innerHTML = '';
  rows.forEach(r => {
    const statusClass = r.status === 'LOW' ? 'status-low' : 'status-ok';
    tbody.insertAdjacentHTML('beforeend', rowHTML([
      `${r.product_name} (${r.product_id})`,
      r.available,
      r.reorder_level,
      `<span class="${statusClass}">${r.status}</span>`,
      r.supplier_name || '—',
      r.lead_time_days ?? '—',
      r.moq ?? '—',
      r.contact_email || '—'
    ]));
  });
}

async function loadReorderTable() {
  if (!document.querySelector('#reorderTable tbody')) return;

  const rows = await jsonGet('/api/reorder');
  const tbody = document.querySelector('#reorderTable tbody');
  tbody.innerHTML = '';
  if (rows.length === 0) {
    tbody.insertAdjacentHTML('beforeend', `<tr><td colspan="9">All products are above reorder levels 🎉</td></tr>`);
    return;
  }
  rows.forEach(r => {
    tbody.insertAdjacentHTML('beforeend', rowHTML([
      `${r.product_name} (${r.product_id})`,
      r.available,
      r.reorder_level,
      r.supplier_name,
      r.lead_time_days,
      r.moq,
      r.suggested_order_qty,
      r.contact_email,
      `<button onclick="restockItem('${r.product_name}', '${r.product_id}')">Restock</button>`
    ]));
  });
}

// ✅ New function for restocking
async function restockItem(productName, productId) {
  const qty = prompt(`Enter quantity to restock for ${productName} (${productId}):`);
  if (qty && !isNaN(qty)) {
    const response = await fetch('/restock', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ product_name: productName, product_id: productId, quantity: parseInt(qty) })
    });
    if (response.ok) {
      alert("Restocked successfully!");
      location.reload();
    } else {
      alert("Error while restocking.");
    }
  }
}

// ✅ Load sales table only on sales_entry.html
async function loadSalesTable() {
  if (!document.querySelector('#salesTable tbody')) return;

  const rows = await jsonGet('/api/sales');
  const tbody = document.querySelector('#salesTable tbody');
  tbody.innerHTML = '';
  if (rows.length === 0) {
    tbody.insertAdjacentHTML('beforeend', `<tr><td colspan="6">No sales records yet</td></tr>`);
    return;
  }
  rows.forEach(r => {
    tbody.insertAdjacentHTML('beforeend', rowHTML([
      r.date,
      r.store_name || r.store_id,
      r.product_name || r.product_id,
      r.quantity,
      r.unit_price,
      r.total
    ]));
  });
}

async function init() {
  await loadKPIs();
  await loadDailySalesChart();
  await loadTopProductsChart();
  await loadInventoryTable();
  await loadReorderTable();
  await loadSalesTable();   // ✅ added
}

document.addEventListener('DOMContentLoaded', init);
