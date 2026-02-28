# UI for URL Shortener

This directory contains the UI components for the URL Shortener API.

## Files

- **index.html** - Standalone HTML/JavaScript UI (no dependencies)
- **streamlit_app.py** - Streamlit-based UI with rich features
- **requirements.txt** - Python dependencies for Streamlit UI

## Running the HTML UI

Simply open `index.html` in any web browser:

```bash
# On Windows
start ui\index.html

# Or double-click the file in File Explorer
```

## Running the Streamlit UI

### Prerequisites
```bash
pip install -r ui/requirements.txt
```

### Start the UI
```bash
streamlit run ui/streamlit_app.py
```

This will open the UI in your default browser at `http://localhost:8501`

## Features

### HTML UI
- Simple and fast
- No dependencies
- Works offline (except API calls)
- QR code generation
- Real-time API status
- URL shortening and statistics

### Streamlit UI
- Rich interactive interface
- Real-time API health monitoring
- History of shortened URLs
- QR code display
- Better error handling
- Statistics visualization

## API Configuration

Both UIs are configured to connect to `http://localhost:8000` by default.

To change the API URL, edit:
- HTML UI: Line 337 in `index.html`
- Streamlit UI: Line 11 in `streamlit_app.py`
