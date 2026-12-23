import os
import uuid
import base64
import io
import requests
import qrcode

from flask import Flask, render_template, request

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "impact-secret-key")

APPS_SCRIPT_URL = (
    "https://script.google.com/macros/s/"
    "AKfycbznbDmqMoTyTftKxXzGI5wqZ2SIMTsYDJbfggqz-szg51JtMwimxVQ6qVA974Ay7VZO/exec"
)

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
    "Other"
]


def create_qr(registration_id):
    checkin_url = (
        f"{BASE_URL.rstrip('/')}/checkin/{registration_id}"
    )

    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4
    )

    qr.add_data(checkin_url)
    qr.make(fit=True)

    image = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    buffer = io.BytesIO()
    image.save(buffer, format="PNG")

    return base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")


def send_to_sheets(data):
    response = requests.post(
        APPS_SCRIPT_URL,
        json=data,
        timeout=30
    )

    response.raise_for_status()
    result = response.json()

    if not result.get("success"):
        raise RuntimeError(
            result.get("message", "Registration failed")
        )

    return result


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/company", methods=["GET", "POST"])
def company_registration():

    if request.method == "GET":
        return render_template(
            "company.html",
            sectors=SECTORS
        )

    data = {
        "action": "register_company",
        "registration_id": str(uuid.uuid4()),
        "company_name": request.form.get("company_name", "").strip(),
        "representative_name": request.form.get("representative_name", "").strip(),
        "job_title": request.form.get("job_title", "").strip(),
        "company_phone": request.form.get("company_phone", "").strip(),
        "representative_phone": request.form.get("representative_phone", "").strip(),
        "company_email": request.form.get("company_email", "").strip(),
        "sector": request.form.get("sector", "").strip(),
        "attendees": request.form.get("attendees", "").strip(),
        "notes": request.form.get("notes", "").strip()
    }

    required = [
        "company_name",
        "representative_name",
        "company_phone",
        "representative_phone",
        "company_email",
        "sector",
        "attendees"
    ]

    for field in required:
        if not data[field]:
            return render_template(
                "company.html",
                sectors=SECTORS,
                error="Please complete all required fields."
            )

    try:
        send_to_sheets(data)

        return render_template(
            "success.html",
            display_name=data["company_name"],
            registration_id=data["registration_id"],
            qr_image=create_qr(data["registration_id"]),
            registration_type="company"
        )

    except Exception as error:
        return render_template(
            "company.html",
            sectors=SECTORS,
            error=str(error)
        )


@app.route("/individual", methods=["GET", "POST"])
def individual_registration():

    if request.method == "GET":
        return render_template("individual.html")

    data = {
        "action": "register_individual",
        "registration_id": str(uuid.uuid4()),
        "full_name": request.form.get("full_name", "").strip(),
        "phone": request.form.get("phone", "").strip(),
        "email": request.form.get("email", "").strip(),
        "age": request.form.get("age", "").strip(),
        "governorate": request.form.get("governorate", "").strip(),
        "status": request.form.get("status", "").strip(),
        "institution": request.form.get("institution", "").strip(),
        "interest": request.form.get("interest", "").strip(),
        "motivation": request.form.get("motivation", "").strip()
    }

    required = [
        "full_name",
        "phone",
        "age",
        "governorate",
        "status",
        "interest",
        "motivation"
    ]

    for field in required:
        if not data[field]:
            return render_template(
                "individual.html",
                error="Please complete all required fields."
            )

    try:
        send_to_sheets(data)

        return render_template(
            "success.html",
            display_name=data["full_name"],
            registration_id=data["registration_id"],
            qr_image=create_qr(data["registration_id"]),
            registration_type="individual"
        )

    except Exception as error:
        return render_template(
            "individual.html",
            error=str(error)
        )


@app.route("/checkin/<registration_id>", methods=["GET", "POST"])
def checkin(registration_id):

    result = None
    error = None

    if request.method == "POST":
        try:
            result = send_to_sheets({
                "action": "checkin",
                "registration_id": registration_id
            })

        except Exception as ex:
            error = str(ex)

    return render_template(
        "checkin.html",
        registration_id=registration_id,
        result=result,
        error=error
    )


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )