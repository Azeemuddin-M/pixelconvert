from flask import Flask, render_template, request, send_file, jsonify
from PIL import Image, ImageOps
import fitz, io, zipfile, os, re

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"}

def ext(name):
    return os.path.splitext(os.path.basename(name or ""))[1].lower()

def safe_stem(name):
    stem = os.path.splitext(os.path.basename(name or "converted"))[0]
    return (re.sub(r"[^A-Za-z0-9._-]+", "_", stem).strip("._") or "converted")[:100]

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/api/pdf-to-jpeg")
def pdf_to_jpeg():
    f = request.files.get("file")
    if not f or not f.filename: return jsonify(error="Choose a PDF first."), 400
    if ext(f.filename) != ".pdf": return jsonify(error="Please upload a PDF file."), 400
    data = f.read()
    if not data: return jsonify(error="The selected PDF is empty."), 400
    try:
        doc = fitz.open(stream=data, filetype="pdf")
        if doc.is_encrypted: return jsonify(error="Password-protected PDFs are not supported."), 400
        if doc.page_count == 0: return jsonify(error="This PDF has no pages."), 400
        out = io.BytesIO()
        stem = safe_stem(f.filename)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for i, page in enumerate(doc, start=1):
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                z.writestr(f"{stem}_page_{i}.jpg", pix.tobytes("jpeg"))
        doc.close()
        out.seek(0)
        return send_file(out, mimetype="application/zip", as_attachment=True,
                         download_name=f"{stem}_jpeg_pages.zip")
    except Exception as e:
        app.logger.exception("PDF conversion failed")
        return jsonify(error=f"PDF conversion failed: {str(e)[:220]}"), 400

@app.post("/api/images-to-pdf")
def images_to_pdf():
    files = [f for f in request.files.getlist("files") if f and f.filename]
    if not files: return jsonify(error="Choose one or more images first."), 400
    images=[]
    try:
        for f in files:
            if ext(f.filename) not in IMAGE_EXTS:
                return jsonify(error=f"Unsupported image file: {os.path.basename(f.filename)}"), 400
            raw=f.read()
            if not raw: return jsonify(error=f"{f.filename} is empty."), 400
            with Image.open(io.BytesIO(raw)) as source:
                images.append(ImageOps.exif_transpose(source).convert("RGB"))
        out=io.BytesIO()
        images[0].save(out, "PDF", save_all=True, append_images=images[1:], resolution=150)
        out.seek(0)
        return send_file(out, mimetype="application/pdf", as_attachment=True,
                         download_name="converted_images.pdf")
    except Exception as e:
        app.logger.exception("Image to PDF conversion failed")
        return jsonify(error=f"Image conversion failed: {str(e)[:220]}"), 400
    finally:
        for im in images:
            try: im.close()
            except Exception: pass

@app.errorhandler(413)
def too_large(_):
    return jsonify(error="Upload exceeds the 100 MB total limit."), 413

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
