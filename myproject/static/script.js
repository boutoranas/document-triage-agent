window.onload = fetchHistory;

function showError(msg) {
	const el = document.getElementById('error-msg');
	el.textContent = msg;
	el.classList.remove('hidden');
}

function clearError() {
	const el = document.getElementById('error-msg');
	el.textContent = '';
	el.classList.add('hidden');
}

async function fetchHistory(params = {}) {
	try {
		const query = new URLSearchParams();
		if (params.message_type) query.set('message_type', params.message_type);
		if (params.needs_review !== undefined && params.needs_review !== '') query.set('needs_review', params.needs_review);

		const url = '/api/triage/history/' + (query.toString() ? '?' + query.toString() : '');
		const response = await fetch(url);
		const data = await response.json();
		const historyList = document.getElementById('history-list');
		historyList.innerHTML = '';

		if (data.length === 0) {
			historyList.innerHTML = '<p class="loading-text">No results.</p>';
			return;
		}

		data.forEach(item => {
			const div = document.createElement('div');
			div.className = 'history-item' + (item.needs_review ? ' needs-review' : '');
			div.innerHTML = `
                <strong>${item.message_type || 'Unknown'}</strong>
                ${item.needs_review ? '<span class="review-badge">Needs Review</span>' : ''}
                <p>${item.original_message.substring(0, 50)}...</p>
                <span class="date">${new Date(item.created_at).toLocaleDateString()}</span>
            `;
			div.addEventListener('click', () => showHistoryResult(div, item));
			historyList.appendChild(div);
		});
	} catch (error) {
		document.getElementById('history-list').innerHTML = '<p class="error-msg">Failed to load history.</p>';
	}
}

function showHistoryResult(clickedDiv, item) {
	document.querySelectorAll('.history-item').forEach(el => el.classList.remove('active'));
	clickedDiv.classList.add('active');

	const display = {
		message_type: item.message_type,
		product: item.product,
		quantity: item.quantity,
		destination: item.destination,
		timeline: item.timeline,
		confidence: item.confidence,
		needs_review: item.needs_review,
	};

	const resultSection = document.getElementById('result-section');
	const resultMessage = document.getElementById('result-message');
	const jsonDisplay = document.getElementById('json-display');

	resultMessage.textContent = item.original_message;
	jsonDisplay.innerText = JSON.stringify(display, null, 2);
	resultSection.classList.remove('hidden');
	resultSection.scrollIntoView({ behavior: 'smooth' });
}

function applyFilters() {
	const message_type = document.getElementById('filter-type').value;
	const needs_review = document.getElementById('filter-review').value;
	fetchHistory({ message_type, needs_review });
}

async function handleTriage() {
	const input = document.getElementById('message-input');
	const button = document.getElementById('submit-btn');
	const resultSection = document.getElementById('result-section');
	const jsonDisplay = document.getElementById('json-display');

	if (!input.value.trim()) return showError("Please enter a message.");

	clearError();
	document.querySelectorAll('.history-item').forEach(el => el.classList.remove('active'));
	document.getElementById('result-message').textContent = '';
	button.disabled = true;
	button.innerText = "Processing...";

	try {
		const response = await fetch('api/triage/', {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ message: input.value })
		});

		const result = await response.json();

		if (!response.ok) {
			showError(result.error || `Server error (${response.status}). Please try again.`);
			return;
		}

		resultSection.classList.remove('hidden');
		jsonDisplay.innerText = JSON.stringify(result, null, 2);

		fetchHistory();

	} catch (error) {
		showError("Could not reach the server. Check that Ollama and Django are running.");
	} finally {
		button.disabled = false;
		button.innerText = "Submit";
	}

}