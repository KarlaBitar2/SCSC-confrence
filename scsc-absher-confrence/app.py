from flask import Flask, render_template, request

import requests

app = Flask(__name__)

GOOGLE_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbzkoGmrsyouI0eHaM4-jCB2-3ykq53jR-CDDf2y5jXE3_Vbm8MZ6aFRUQofsKF3HTZC/exec"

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

PARTICIPATION_TYPES = [

    "Sponsor",

    "Exhibitor",

    "Strategic Partner",

    "Participating Company",

    "Guest"

]

@app.route("/", methods=["GET", "POST"])

def home():

    if request.method == "POST":

        data = {

            "company_name": request.form.get("company_name", "").strip(),

            "representative_name": request.form.get("representative_name", "").strip(),

            "job_title": request.form.get("job_title", "").strip(),

            "company_phone": request.form.get("company_phone", "").strip(),

            "representative_phone": request.form.get("representative_phone", "").strip(),

            "company_email": request.form.get("company_email", "").strip(),

            "company_sector": request.form.get("company_sector", "").strip(),

            "attendees": request.form.get("attendees", "").strip(),

            "participation_type": request.form.get("participation_type", "").strip(),

            
            "notes": request.form.get("notes", "").strip()

        }

        required_fields = [

            "company_name",

            "representative_name",

            "job_title",

            "company_phone",

            "representative_phone",

            "company_email",

            "company_sector",

            "attendees",

            "participation_type"

        ]

        if any(not data[field] for field in required_fields):

            return render_template(

                "index.html",

                sectors=SECTORS,

                participation_types=PARTICIPATION_TYPES,

                error="Please fill in all required fields."

            )

        try:

            response = requests.post(

                GOOGLE_SCRIPT_URL,

                json=data,

                timeout=30

            )

            response.raise_for_status()

            result = response.json()

            if result.get("success"):

                return render_template(

                    "success.html",

                    company_name=data["company_name"]

                )

            raise Exception(result.get("message", "Registration failed"))

        except Exception as e:

            print("Registration Error:", e)

            return render_template(

                "index.html",

                sectors=SECTORS,

                participation_types=PARTICIPATION_TYPES,

                error="Something went wrong. Please try again."

            )

    return render_template(

        "index.html",

        sectors=SECTORS,

        participation_types=PARTICIPATION_TYPES

    )

@app.route("/health")

def health():

    return "Application is running!"

if __name__== "__main__":

    app.run(debug=True)