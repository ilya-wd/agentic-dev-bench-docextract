"""Web UI for document extraction."""

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()

# Self-contained HTML page with embedded CSS and JavaScript
HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DocExtract - Document Extraction</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }

        h1 {
            margin-bottom: 10px;
            color: #2c3e50;
        }

        .subtitle {
            color: #7f8c8d;
            margin-bottom: 30px;
        }

        .form-group {
            margin-bottom: 20px;
        }

        label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: #2c3e50;
        }

        textarea {
            width: 100%;
            min-height: 200px;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
            font-size: 14px;
            resize: vertical;
        }

        textarea:focus {
            outline: none;
            border-color: #3498db;
        }

        button {
            background: #3498db;
            color: white;
            padding: 12px 30px;
            border: none;
            border-radius: 4px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.2s;
        }

        button:hover:not(:disabled) {
            background: #2980b9;
        }

        button:disabled {
            background: #95a5a6;
            cursor: not-allowed;
        }

        .loading {
            display: none;
            margin-top: 20px;
            padding: 15px;
            background: #e8f4f8;
            border-left: 4px solid #3498db;
            border-radius: 4px;
            color: #2c3e50;
        }

        .loading.show {
            display: block;
        }

        .error {
            display: none;
            margin-top: 20px;
            padding: 15px;
            background: #fadbd8;
            border-left: 4px solid #e74c3c;
            border-radius: 4px;
            color: #c0392b;
        }

        .error.show {
            display: block;
        }

        .results {
            display: none;
            margin-top: 30px;
        }

        .results.show {
            display: block;
        }

        .results h2 {
            margin-bottom: 15px;
            color: #27ae60;
        }

        .results-content {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 4px;
            border: 1px solid #dee2e6;
            overflow-x: auto;
        }

        pre {
            margin: 0;
            font-family: 'Courier New', monospace;
            font-size: 13px;
            line-height: 1.5;
        }

        .metadata {
            margin-top: 15px;
            padding: 12px;
            background: #e8f4f8;
            border-radius: 4px;
            font-size: 14px;
            color: #34495e;
        }

        @media (max-width: 768px) {
            .container {
                padding: 20px;
            }

            textarea {
                min-height: 150px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>DocExtract</h1>
        <p class="subtitle">Extract structured data from documents using LLMs</p>

        <form id="extractForm">
            <div class="form-group">
                <label for="documentText">Paste your document text here:</label>
                <textarea
                    id="documentText"
                    name="documentText"
                    placeholder="Paste invoice or document text here..."
                    required
                ></textarea>
            </div>

            <button type="submit" id="extractBtn">Extract Data</button>
        </form>

        <div id="loading" class="loading">
            <strong>Processing...</strong> Extracting data from your document.
        </div>

        <div id="error" class="error"></div>

        <div id="results" class="results">
            <h2>Extraction Results</h2>
            <div class="results-content">
                <pre id="resultData"></pre>
            </div>
            <div class="metadata" id="metadata"></div>
        </div>
    </div>

    <script>
        const form = document.getElementById('extractForm');
        const textArea = document.getElementById('documentText');
        const extractBtn = document.getElementById('extractBtn');
        const loading = document.getElementById('loading');
        const error = document.getElementById('error');
        const results = document.getElementById('results');
        const resultData = document.getElementById('resultData');
        const metadata = document.getElementById('metadata');

        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const text = textArea.value.trim();
            if (!text) {
                showError('Please enter document text');
                return;
            }

            // Hide previous results/errors
            hideAll();

            // Show loading state
            loading.classList.add('show');
            extractBtn.disabled = true;

            try {
                const response = await fetch('/extract', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ text }),
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(data.detail || data.error || 'Extraction failed');
                }

                // Show results
                showResults(data);

            } catch (err) {
                showError(err.message || 'Could not reach extraction service');
            } finally {
                loading.classList.remove('show');
                extractBtn.disabled = false;
            }
        });

        function showResults(data) {
            resultData.textContent = JSON.stringify(data.result, null, 2);

            const meta = data.metadata;
            metadata.innerHTML = `
                <strong>Metadata:</strong>
                Tokens used: ${meta.tokens_used} |
                Attempts: ${meta.attempts} |
                Latency: ${Math.round(meta.latency_ms)}ms
            `;

            results.classList.add('show');
        }

        function showError(message) {
            error.textContent = message;
            error.classList.add('show');
        }

        function hideAll() {
            error.classList.remove('show');
            results.classList.remove('show');
        }
    </script>
</body>
</html>
"""


@router.get("/", response_class=HTMLResponse)
async def serve_ui() -> str:
    """Serve the web UI."""
    return HTML_PAGE
