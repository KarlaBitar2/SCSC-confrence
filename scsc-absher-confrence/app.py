import os
import requests

from flask import Flask, render_template, request

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "FLASK_SECRET_KEY",
    "change-this-before-deployment"
)

# Google Apps Script URL
APPS_SCRIPT_URL = (
    "https://script.google.com/macros/s/"
    "AKfycbznbDmqMoTyTftKxXzGI5wqZ2SIMTsYDJbfggqz-szg51JtMwimxVQ6qVA974Ay7VZO/exec"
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
                    "Google Sheets could not save the registration."
                )
            )

    except Exception:
        app.logger.exception(
            "Could not save registration to Google Sheets."
        )

        return render_template(
            "index.html",
            sectors=SECTORS,
            error=(
                "We could not save your registration right now. "
                "Please try again or contact the reception team."
            ),
            data=data
        ), 503

    return render_template(
        "success.html",
        company_name=data["company_name"]
    )


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(debug=True)
