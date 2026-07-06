const input = document.getElementById('resistance-input');
const btn = document.getElementById('predict-btn');
const errorMsg = document.getElementById('error-msg');
const resultsCard = document.getElementById('results-card');
const resultsTableBody = document.querySelector('#results-table tbody');
const scopeGrid = document.getElementById('scope-grid');

const historyCard = document.getElementById('history-card');
const historyTableBody = document.querySelector('#history-table tbody');
const clearHistoryBtn = document.getElementById('clear-history-btn');

const HISTORY_KEY = 'rgbv_prediction_history';
const MAX_HISTORY_ENTRIES = 100;

// ---------------- History: localStorage helpers ----------------

function loadHistory() {
  try {
    const raw = localStorage.getItem(HISTORY_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch (err) {
    console.error('Could not read prediction history:', err);
    return [];
  }
}

function saveHistory(entries) {
  try {
    localStorage.setItem(HISTORY_KEY, JSON.stringify(entries));
  } catch (err) {
    console.error('Could not save prediction history:', err);
  }
}

function addToHistory(predictions) {
  const timestamp = new Date().toLocaleString();
  const entries = loadHistory();

  predictions.forEach(p => {
    entries.unshift({ time: timestamp, R: p.R, Vr: p.Vr, Vg: p.Vg, Vb: p.Vb });
  });

  // Keep only the most recent entries so storage doesn't grow indefinitely
  const trimmed = entries.slice(0, MAX_HISTORY_ENTRIES);
  saveHistory(trimmed);
  renderHistory(trimmed);
}

function renderHistory(entries) {
  if (!entries.length) {
    historyCard.style.display = 'none';
    return;
  }

  historyTableBody.innerHTML = '';
  entries.forEach(e => {
    const row = document.createElement('tr');
    row.innerHTML = `
      <td>${e.time}</td>
      <td>${e.R}</td>
      <td>${e.Vr}</td>
      <td>${e.Vg}</td>
      <td>${e.Vb}</td>
    `;
    historyTableBody.appendChild(row);
  });

  historyCard.style.display = 'block';
}

clearHistoryBtn.addEventListener('click', () => {
  saveHistory([]);
  renderHistory([]);
});

// Load and display any saved history as soon as the page opens
renderHistory(loadHistory());

async function predict() {
  errorMsg.textContent = '';
  const raw = input.value.trim();

  if (!raw) {
    errorMsg.textContent = 'Please enter at least one resistance value.';
    return;
  }

  const resistances = raw
    .split(',')
    .map(v => v.trim())
    .filter(v => v.length > 0)
    .map(Number);

  if (resistances.some(v => isNaN(v) || v <= 0)) {
    errorMsg.textContent = 'All values must be positive numbers (kΩ).';
    return;
  }

  btn.disabled = true;
  btn.querySelector('span').textContent = 'Running...';

  try {
    const res = await fetch('/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ resistances })
    });

    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.error || 'Prediction failed');
    }

    renderResults(data.predictions);
    addToHistory(data.predictions);
  } catch (err) {
    errorMsg.textContent = err.message;
    resultsCard.style.display = 'none';
  } finally {
    btn.disabled = false;
    btn.querySelector('span').textContent = 'Run Inference';
  }
}

function renderResults(predictions) {
  // Big oscilloscope-style readout for the first value
  const first = predictions[0];
  scopeGrid.innerHTML = `
    <div class="scope-cell r">
      <span class="ch-label">V<sub>R</sub></span>
      <span class="ch-value">${first.Vr.toFixed(3)} V</span>
    </div>
    <div class="scope-cell g">
      <span class="ch-label">V<sub>G</sub></span>
      <span class="ch-value">${first.Vg.toFixed(3)} V</span>
    </div>
    <div class="scope-cell b">
      <span class="ch-label">V<sub>B</sub></span>
      <span class="ch-value">${first.Vb.toFixed(3)} V</span>
    </div>
  `;

  // Full table for all entered values (including the first)
  resultsTableBody.innerHTML = '';
  predictions.forEach(p => {
    const row = document.createElement('tr');
    row.innerHTML = `
      <td>${p.R}</td>
      <td>${p.Vr}</td>
      <td>${p.Vg}</td>
      <td>${p.Vb}</td>
    `;
    resultsTableBody.appendChild(row);
  });

  resultsCard.style.display = 'block';
}

btn.addEventListener('click', predict);
input.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') predict();
});
