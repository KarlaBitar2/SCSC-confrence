import os
import io
import uuid
import base64
import requests
import qrcode

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "FLASK_SECRET_KEY",
    "change-this-before-deployment"
)

APPS_SCRIPT_URL = (
    "https://script.google.com/macros/s/"
    "AKfycbznbDmqMoTyTftKxXzGI5wqZ2SIMTsYDJbfggqz-szg51JtMwimxVQ6qVA974Ay7VZO/exec"
)

# Local testing URL.
# Replace with your Render URL when deploying.
BASE_URL = os.environ.get(
    "BASE_URL",
    "https://scsc-confrence.onrender.com"
)

SECTORS = [
    "Information Technology & Software",
    "Telecommunications",
    "Banking & Finance",
    "Healthcare & Pharmaceuticals",
    "Education & Training",
    "Engineering & Construction",
    "Manufacturing & Industry",
    "Trade & Retail",
    "Food & Beverage",
    "Agriculture",
    "Energy & Renewable Energy",
    "Tourism & Hospitality",
    "Transportation & Logistics",
    "Media & Marketing",
    "Consulting & Business Services",
    "NGOs",
    "Other",
]


def create_qr(registration_id):
    checkin_url = (
        f"{BASE_URL.rstrip('/')}/checkin/"
        f"{registration_id}"
    )

    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4
    )

    qr.add_data(checkin_url)
    qr.make(fit=True)

    image = qr.make_image(
        fill_color="#1c3d4f",
        back_color="white"
    )

    buffer = io.BytesIO()

    image.save(buffer, format="PNG")

    return base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")


@app.route("/", methods=["GET", "POST"])
def register():

    if request.method == "GET":
        return render_template(
            "index.html",
            sectors=SECTORS
        )

    data = {
        "company_name": request.form.get(
            "company_name", ""
        ).strip(),

        "representative_name": request.form.get(
            "representative_name", ""
        ).strip(),

        "job_title": request.form.get(
            "job_title", ""
        ).strip(),

        "company_phone": request.form.get(
            "company_phone", ""
        ).strip(),

        "representative_phone": request.form.get(
            "representative_phone", ""
        ).strip(),

        "company_email": request.form.get(
            "company_email", ""
        ).strip(),

        "sector": request.form.get(
            "sector", ""
        ).strip(),

        "attendees": request.form.get(
            "attendees", ""
        ).strip(),

        "notes": request.form.get(
            "notes", ""
        ).strip(),
    }

    required_fields = [
        "company_name",
        "representative_name",
        "job_title",
        "company_phone",
        "representative_phone",
        "company_email",
        "sector",
        "attendees",
    ]

    if any(not data[field] for field in required_fields):
        return render_template(
            "index.html",
            sectors=SECTORS,
            error="Please complete all required fields.",
            data=data
        ), 400

    if data["sector"] not in SECTORS:
        return render_template(
            "index.html",
            sectors=SECTORS,
            error="Please select a valid company sector.",
            data=data
        ), 400

    try:
        attendees = int(data["attendees"])

        if attendees < 1:
            raise ValueError

    except ValueError:
        return render_template(
            "index.html",
            sectors=SECTORS,
            error="Number of attendees must be at least 1.",
            data=data
        ), 400

    data["attendees"] = attendees

    # Generate unique registration ID
    registration_id = str(uuid.uuid4())

    data["registration_id"] = registration_id
    data["action"] = "register"

    try:
        response = requests.post(
            APPS_SCRIPT_URL,
            json=data,
            timeout=30
        )

        response.raise_for_status()

        result = response.json()

        if not result.get("success"):
            raise RuntimeError(
                result.get(
                    "message",
                    "Google Sheets could not save registration."
                )
            )

        # Generate QR only after successful saving
        qr_image = create_qr(registration_id)

    except Exception:
        app.logger.exception(
            "Registration failed."
        )

        return render_template(
            "index.html",
            sectors=SECTORS,
            error=(
                "We could not save your registration right now. "
                "Please try again."
            ),
            data=data
        ), 503

    return render_template(
        "success.html",
        company_name=data["company_name"],
        registration_id=registration_id,
        qr_image=qr_image
    )


@app.route("/checkin/<registration_id>", methods=["GET", "POST"])
def checkin(registration_id):

    if request.method == "GET":
        return render_template(
            "checkin.html",
            registration_id=registration_id
        )

    try:
        response = requests.post(
            APPS_SCRIPT_URL,
            json={
                "action": "checkin",
                "registration_id": registration_id
            },
            timeout=30
        )

        response.raise_for_status()

        result = response.json()

        return render_template(
            "checkin.html",
            registration_id=registration_id,
            result=result
        )

    except Exception:
        app.logger.exception(
            "Check-in failed."
        )

        return render_template(
            "checkin.html",
            registration_id=registration_id,
            error="Could not confirm attendance. Please try again."
        ), 503


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
