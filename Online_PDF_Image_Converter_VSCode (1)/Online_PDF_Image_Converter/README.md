# PixelConvert website project

## Run locally in VS Code (Windows)
1. Install Python 3.10+ from https://www.python.org/downloads/
2. Extract this ZIP and open the `Online_PDF_Image_Converter` folder in VS Code.
3. Terminal → New Terminal, then run:
   ```bat
   py -m pip install -r requirements.txt
   py app.py
   ```
4. Visit http://127.0.0.1:5000

Or double-click `run_website.bat`.

## Functions
- PDF to JPEG: all pages converted into JPEGs and downloaded as one ZIP.
- Multiple JPEG/PNG/WEBP/BMP/TIFF images to one PDF.
- Drag/drop and browse UI, responsive layout, client-side download handling.
- Upload cap is 100 MB per request.

## Public deployment
For a Python host (e.g. Render), install using `pip install -r requirements.txt`, start with `gunicorn app:app`. Configure host request limits and operational monitoring. For public production, consider rate limits, abuse prevention, privacy notice, and async jobs for larger documents. Uploaded contents are processed in memory and aren't intentionally persisted by the app.
