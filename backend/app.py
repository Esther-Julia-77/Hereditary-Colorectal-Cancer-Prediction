from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# -------------------------------
# HOME ROUTE
# -------------------------------
@app.route("/")
def home():
    return "🔥 CRC Backend Running on Port 5001 🔥"

# -------------------------------
# RISK CALCULATION FUNCTION
# -------------------------------
def calculate_risk(data):
    score = 0

    # -------------------------------
    # GENETIC (IMPROVED)
    # -------------------------------
    genes = ['MLH1', 'MSH2', 'MSH6', 'PMS2', 'APC']
    for g in genes:
        value = data.get(g, 0)

        if value > 0.7:
            score += 4
        elif value > 0.5:
            score += 2

    # -------------------------------
    # FAMILY COUNT
    # -------------------------------
    family = data.get('Family_CRC_Count', 0)

    if family >= 5:
        score += 6
    elif family >= 3:
        score += 4
    elif family >= 1:
        score += 2

    # -------------------------------
    # FAMILY AGE-BASED RISK
    # -------------------------------
    family_members = [
        'Father_CRC_Age', 'Mother_CRC_Age',
        'PGF', 'PGM', 'MGF', 'MGM',
        'GGF1', 'GGM1', 'GGF2', 'GGM2'
    ]

    for member in family_members:
        age = data.get(member, 0)

        if age > 0:
            if age < 50:
                score += 3
            elif age < 60:
                score += 2
            else:
                score += 1

    # -------------------------------
    # AGE
    # -------------------------------
    age = data.get('Age', 0)

    if age > 60:
        score += 3
    elif age > 45:
        score += 2

    # -------------------------------
    # LIFESTYLE
    # -------------------------------
    if data.get('Smoking_Years', 0) > 10:
        score += 2

    if data.get('Alcohol_Units', 0) > 3:
        score += 2

    if data.get('BMI', 0) > 30:
        score += 2

    return score


# -------------------------------
# PREDICTION ROUTE
# -------------------------------
@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.json

        score = calculate_risk(data)

        # -------------------------------
        # FINAL BALANCED CLASSIFICATION
        # -------------------------------
        if score <= 5:
            risk = "Low"
            percentage = round((score / 5) * 100, 2)

        elif score <= 14:
            risk = "Medium"
            percentage = round((score / 14) * 100, 2)

        else:
            risk = "High"
            percentage = round(min((score / 25) * 100, 100), 2)

        return jsonify({
            "risk": risk,
            "percentage": percentage
        })

    except Exception as e:
        return jsonify({"error": str(e)})


# -------------------------------
# RUN SERVER
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5001)