import os
import tempfile
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from docextract.llm.openai_provider import OpenAIProvider
from docextract.llm.token_tracker import TokenTracker
from docextract.pipeline.orchestrator import ExtractionError, Orchestrator
from docextract.pipeline.validator import ValidationError
from docextract.tools.markdown_reader import MarkdownReader
from docextract.tools.text_reader import DocumentReadError, TextReader

app = FastAPI(title="DocExtract API", version="0.1.0")


class ExtractionRequest(BaseModel):
    text: str


class ExtractionResponse(BaseModel):
    invoice: dict[str, Any]
    session_id: str
    attempts: int
    total_tokens: int
    total_latency_ms: float
    source: str


# Build orchestrator with token tracking (matches CLI pattern)
_READERS = {
    ".txt": TextReader(),
    ".md": MarkdownReader(),
}
provider = OpenAIProvider()
tracker = TokenTracker(provider)
orchestrator = Orchestrator(client=tracker, readers=_READERS, max_retries=2)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def root() -> str:
    """Serve web UI for document extraction."""
    # ruff: noqa: E501
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>DocExtract - Invoice Extraction</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                background: #f5f5f5;
                padding: 20px;
                line-height: 1.6;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                border-radius: 8px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                padding: 30px;
            }
            h1 {
                color: #333;
                margin-bottom: 10px;
                font-size: 28px;
            }
            .subtitle {
                color: #666;
                margin-bottom: 30px;
                font-size: 14px;
            }
            .input-section {
                margin-bottom: 20px;
            }
            label {
                display: block;
                font-weight: 600;
                margin-bottom: 8px;
                color: #333;
            }
            textarea {
                width: 100%;
                min-height: 200px;
                padding: 12px;
                border: 2px solid #ddd;
                border-radius: 4px;
                font-family: 'Courier New', monospace;
                font-size: 13px;
                resize: vertical;
            }
            textarea:focus {
                outline: none;
                border-color: #4a90e2;
            }
            .button-group {
                display: flex;
                gap: 10px;
                margin-bottom: 30px;
            }
            button {
                padding: 12px 24px;
                border: none;
                border-radius: 4px;
                font-size: 14px;
                font-weight: 600;
                cursor: pointer;
                transition: background 0.2s;
            }
            .btn-primary {
                background: #4a90e2;
                color: white;
            }
            .btn-primary:hover:not(:disabled) {
                background: #357abd;
            }
            .btn-primary:disabled {
                background: #ccc;
                cursor: not-allowed;
            }
            .btn-secondary {
                background: #f0f0f0;
                color: #333;
            }
            .btn-secondary:hover {
                background: #e0e0e0;
            }
            .results-section {
                display: none;
            }
            .results-section.visible {
                display: block;
            }
            .view-toggle {
                margin-bottom: 15px;
            }
            .error {
                background: #fee;
                border: 2px solid #fcc;
                border-radius: 4px;
                padding: 15px;
                color: #c00;
                margin-bottom: 20px;
            }
            .error strong {
                display: block;
                margin-bottom: 5px;
            }
            .json-view {
                background: #f8f8f8;
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 15px;
                overflow-x: auto;
            }
            .json-view pre {
                margin: 0;
                font-family: 'Courier New', monospace;
                font-size: 13px;
                line-height: 1.5;
            }
            .structured-view {
                display: none;
            }
            .structured-view.visible {
                display: block;
            }
            .field-group {
                margin-bottom: 25px;
            }
            .field-group h3 {
                color: #333;
                font-size: 18px;
                margin-bottom: 12px;
                padding-bottom: 8px;
                border-bottom: 2px solid #e0e0e0;
            }
            .field-row {
                display: grid;
                grid-template-columns: 200px 1fr;
                gap: 15px;
                padding: 8px 0;
                border-bottom: 1px solid #f0f0f0;
            }
            .field-label {
                font-weight: 600;
                color: #555;
            }
            .field-value {
                color: #333;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin-top: 10px;
            }
            th, td {
                text-align: left;
                padding: 10px;
                border-bottom: 1px solid #e0e0e0;
            }
            th {
                background: #f8f8f8;
                font-weight: 600;
                color: #333;
            }
            .metrics {
                background: #f0f7ff;
                border: 1px solid #d0e7ff;
                border-radius: 4px;
                padding: 15px;
                margin-top: 20px;
                font-size: 13px;
            }
            .metrics h4 {
                margin-bottom: 8px;
                color: #333;
            }
            .metrics-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 10px;
            }
            .metric-item {
                display: flex;
                justify-content: space-between;
            }
            .metric-label {
                color: #666;
            }
            .metric-value {
                font-weight: 600;
                color: #333;
            }
            .loading {
                display: none;
                color: #666;
                font-style: italic;
                margin-top: 10px;
            }
            .loading.visible {
                display: block;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>DocExtract - Invoice Extraction</h1>
            <p class="subtitle">Paste invoice document text below to extract structured data</p>

            <div class="input-section">
                <label for="documentText">Document Text</label>
                <textarea id="documentText" placeholder="Paste your invoice text here..."></textarea>
            </div>

            <div class="button-group">
                <button id="extractBtn" class="btn-primary">Extract Invoice Data</button>
                <button id="clearBtn" class="btn-secondary">Clear</button>
            </div>

            <div id="loading" class="loading">Extracting data, please wait...</div>

            <div id="error" class="error" style="display: none;">
                <strong>Error</strong>
                <div id="errorMessage"></div>
            </div>

            <div id="results" class="results-section">
                <div class="view-toggle">
                    <button id="jsonViewBtn" class="btn-secondary">JSON View</button>
                    <button id="structuredViewBtn" class="btn-secondary">Structured View</button>
                </div>

                <div id="jsonView" class="json-view">
                    <pre id="jsonContent"></pre>
                </div>

                <div id="structuredView" class="structured-view">
                    <!-- Dynamically populated by JavaScript -->
                </div>

                <div class="metrics">
                    <h4>Extraction Metrics</h4>
                    <div class="metrics-grid">
                        <div class="metric-item">
                            <span class="metric-label">Session ID:</span>
                            <span class="metric-value" id="metricSessionId">-</span>
                        </div>
                        <div class="metric-item">
                            <span class="metric-label">Attempts:</span>
                            <span class="metric-value" id="metricAttempts">-</span>
                        </div>
                        <div class="metric-item">
                            <span class="metric-label">Total Tokens:</span>
                            <span class="metric-value" id="metricTokens">-</span>
                        </div>
                        <div class="metric-item">
                            <span class="metric-label">Latency:</span>
                            <span class="metric-value" id="metricLatency">-</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <script>
            // State
            let currentData = null;
            let currentView = 'json';

            // Elements
            const documentText = document.getElementById('documentText');
            const extractBtn = document.getElementById('extractBtn');
            const clearBtn = document.getElementById('clearBtn');
            const loading = document.getElementById('loading');
            const error = document.getElementById('error');
            const errorMessage = document.getElementById('errorMessage');
            const results = document.getElementById('results');
            const jsonView = document.getElementById('jsonView');
            const structuredView = document.getElementById('structuredView');
            const jsonViewBtn = document.getElementById('jsonViewBtn');
            const structuredViewBtn = document.getElementById('structuredViewBtn');

            // Extract button handler
            extractBtn.addEventListener('click', async () => {
                const text = documentText.value.trim();

                if (!text) {
                    showError('Please enter document text');
                    return;
                }

                // Reset UI
                hideError();
                hideResults();
                showLoading();
                extractBtn.disabled = true;

                try {
                    const response = await fetch('/extract', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ text: text })
                    });

                    const data = await response.json();

                    if (!response.ok) {
                        // Handle error response
                        const errorMsg = data.detail?.message || data.detail || 'Extraction failed';
                        showError(errorMsg);
                        return;
                    }

                    // Success - display results
                    currentData = data;
                    displayResults(data);

                } catch (err) {
                    showError('Network error: ' + err.message);
                } finally {
                    hideLoading();
                    extractBtn.disabled = false;
                }
            });

            // Clear button handler
            clearBtn.addEventListener('click', () => {
                documentText.value = '';
                hideError();
                hideResults();
                currentData = null;
            });

            // View toggle handlers
            jsonViewBtn.addEventListener('click', () => switchView('json'));
            structuredViewBtn.addEventListener('click', () => switchView('structured'));

            // Helper functions
            function showLoading() {
                loading.classList.add('visible');
            }

            function hideLoading() {
                loading.classList.remove('visible');
            }

            function showError(msg) {
                errorMessage.textContent = msg;
                error.style.display = 'block';
            }

            function hideError() {
                error.style.display = 'none';
            }

            function showResults() {
                results.classList.add('visible');
            }

            function hideResults() {
                results.classList.remove('visible');
            }

            function displayResults(data) {
                // Update metrics
                document.getElementById('metricSessionId').textContent = data.session_id;
                document.getElementById('metricAttempts').textContent = data.attempts;
                document.getElementById('metricTokens').textContent = data.total_tokens;
                document.getElementById('metricLatency').textContent = data.total_latency_ms.toFixed(2) + ' ms';

                // Update JSON view
                document.getElementById('jsonContent').textContent = JSON.stringify(data.invoice, null, 2);

                // Update structured view
                renderStructuredView(data.invoice);

                // Show results with current view
                showResults();
                switchView(currentView);
            }

            function switchView(view) {
                currentView = view;

                if (view === 'json') {
                    jsonView.style.display = 'block';
                    structuredView.classList.remove('visible');
                    jsonViewBtn.style.background = '#4a90e2';
                    jsonViewBtn.style.color = 'white';
                    structuredViewBtn.style.background = '#f0f0f0';
                    structuredViewBtn.style.color = '#333';
                } else {
                    jsonView.style.display = 'none';
                    structuredView.classList.add('visible');
                    structuredViewBtn.style.background = '#4a90e2';
                    structuredViewBtn.style.color = 'white';
                    jsonViewBtn.style.background = '#f0f0f0';
                    jsonViewBtn.style.color = '#333';
                }
            }

            function renderStructuredView(invoice) {
                // Build structured HTML display
                const html = `
                    <div class="field-group">
                        <h3>Invoice Details</h3>
                        <div class="field-row">
                            <div class="field-label">Vendor Name:</div>
                            <div class="field-value">${escapeHtml(invoice.vendor_name)}</div>
                        </div>
                        <div class="field-row">
                            <div class="field-label">Invoice Number:</div>
                            <div class="field-value">${escapeHtml(invoice.invoice_number)}</div>
                        </div>
                        <div class="field-row">
                            <div class="field-label">Invoice Date:</div>
                            <div class="field-value">${escapeHtml(invoice.invoice_date)}</div>
                        </div>
                        <div class="field-row">
                            <div class="field-label">Due Date:</div>
                            <div class="field-value">${invoice.due_date ? escapeHtml(invoice.due_date) : 'N/A'}</div>
                        </div>
                        <div class="field-row">
                            <div class="field-label">Currency:</div>
                            <div class="field-value">${escapeHtml(invoice.currency || 'USD')}</div>
                        </div>
                    </div>

                    <div class="field-group">
                        <h3>Line Items</h3>
                        <table>
                            <thead>
                                <tr>
                                    <th>Description</th>
                                    <th>Quantity</th>
                                    <th>Unit Price</th>
                                    <th>Total</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${invoice.line_items.map(item => `
                                    <tr>
                                        <td>${escapeHtml(item.description)}</td>
                                        <td>${item.quantity}</td>
                                        <td>${formatCurrency(item.unit_price, invoice.currency)}</td>
                                        <td>${formatCurrency(item.total, invoice.currency)}</td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>

                    <div class="field-group">
                        <h3>Totals</h3>
                        <div class="field-row">
                            <div class="field-label">Subtotal:</div>
                            <div class="field-value">${formatCurrency(invoice.subtotal, invoice.currency)}</div>
                        </div>
                        <div class="field-row">
                            <div class="field-label">Tax Amount:</div>
                            <div class="field-value">${invoice.tax_amount !== null ? formatCurrency(invoice.tax_amount, invoice.currency) : 'N/A'}</div>
                        </div>
                        <div class="field-row">
                            <div class="field-label">Total Amount:</div>
                            <div class="field-value"><strong>${formatCurrency(invoice.total_amount, invoice.currency)}</strong></div>
                        </div>
                    </div>

                    ${invoice.notes ? `
                        <div class="field-group">
                            <h3>Notes</h3>
                            <div class="field-value">${escapeHtml(invoice.notes)}</div>
                        </div>
                    ` : ''}
                `;

                structuredView.innerHTML = html;
            }

            function escapeHtml(text) {
                const div = document.createElement('div');
                div.textContent = text;
                return div.innerHTML;
            }

            function formatCurrency(amount, currency) {
                return new Intl.NumberFormat('en-US', {
                    style: 'currency',
                    currency: currency || 'USD'
                }).format(amount);
            }
        </script>
    </body>
    </html>
    """


@app.post("/extract", response_model=ExtractionResponse)
def extract_endpoint(request: ExtractionRequest) -> ExtractionResponse:
    """Extract structured data from document text."""
    # Validate document text is not empty (400 Bad Request)
    if request.text.strip() == "":
        raise HTTPException(status_code=400, detail="Document text cannot be empty")

    try:
        # Write text to temp file for Orchestrator (it expects file path)
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write(request.text)
            temp_path = f.name

        try:
            result = orchestrator.extract(temp_path)
            return ExtractionResponse(
                invoice=result.invoice.model_dump(),
                session_id=result.session_id,
                attempts=result.attempts,
                total_tokens=result.total_tokens,
                total_latency_ms=result.total_latency_ms,
                source=result.source,
            )
        finally:
            os.unlink(temp_path)
    except DocumentReadError as exc:
        # Invalid document content (422 Unprocessable Entity)
        raise HTTPException(
            status_code=422,
            detail={"error": "Invalid document content", "message": str(exc)},
        )
    except ValidationError as exc:
        # LLM output validation failure (422 Unprocessable Entity)
        raise HTTPException(
            status_code=422,
            detail={"error": "Validation failed", "message": exc.message},
        )
    except ExtractionError as exc:
        # Extraction failure after retries (500 Internal Server Error)
        raise HTTPException(
            status_code=500,
            detail={"error": "Extraction failed", "message": str(exc)},
        )
