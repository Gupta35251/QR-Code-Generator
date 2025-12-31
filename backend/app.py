import os
import qrcode
from PIL import Image
import sqlite3
from flask import Flask, render_template, request

app = Flask(__name__, template_folder="templates", static_folder="static")

# Create static folder if missing
if not os.path.exists("static"):
    os.makedirs("static")

# Database setup
conn = sqlite3.connect("medicine.db", check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS expiry_codes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    expiry_code TEXT,
    batch_no TEXT,
    qr_path TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()

# Generate small QR
def generate_small_qr(data, file_path):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=2,
        border=1
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    img = img.resize((90, 90), Image.Resampling.LANCZOS)
    img.save(file_path)

@app.route("/", methods=["GET", "POST"])
def index():
    qr_path = None

    if request.method == "POST":
        expiry = request.form["expiry"]
        batch = request.form.get("batch", "")

        if len(expiry) != 4 or not expiry.isdigit():
            return "Invalid expiry format. Use MMYY"

        file_path = f"static/qr_{expiry}.png"
        generate_small_qr(expiry, file_path)

        cur.execute("INSERT INTO expiry_codes (expiry_code, batch_no, qr_path) VALUES (?, ?, ?)",
                    (expiry, batch, file_path))
        conn.commit()

        qr_path = "/" + file_path

    return render_template("index.html", qr_path=qr_path)

if __name__ == "__main__":
    app.run(debug=True)
