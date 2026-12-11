from io import BytesIO
import base64

import qrcode
from flask import Flask, render_template, request, send_file, redirect, url_for

app = Flask(__name__)


def create_qr(url):
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4
    )
    qr.add_data(url)
    qr.make(fit=True)
    return qr.make_image(fill_color="black", back_color="white")


@app.route("/", methods=["GET", "POST"])
def home():
    qr_image = None
    entered_url = ""
    error = None

    if request.method == "POST":
        entered_url = request.form.get("url", "").strip()

        if not entered_url:
            error = "Please enter a URL."
        else:
            try:
                image = create_qr(entered_url)
                output = BytesIO()
                image.save(output, format="PNG")
                qr_image = base64.b64encode(output.getvalue()).decode("utf-8")
            except Exception:
                error = "Could not generate QR code. Please check the URL."

    return render_template(
        "index.html",
        qr_image=qr_image,
        entered_url=entered_url,
        error=error
    )


@app.route("/download", methods=["POST"])
def download():
    url = request.form.get("url", "").strip()

    if not url:
        return redirect(url_for("home"))

    image = create_qr(url)
    output = BytesIO()
    image.save(output, format="PNG")
    output.seek(0)

    return send_file(
        output,
        mimetype="image/png",
        as_attachment=True,
        download_name="QR_Code.png"
    )


if __name__ == "__main__":
    app.run(debug=True)
