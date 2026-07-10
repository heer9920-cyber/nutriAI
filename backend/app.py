"""
app.py — Flask REST API for Diet Recommendation System
Replaces the broken Streamlit interface.
"""

import traceback
import os

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

# Configure static folder pointing to frontend directory
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
app = Flask(__name__, static_folder=frontend_dir, static_url_path="")
CORS(app, resources={r"/api/*": {"origins": "*"}})

@app.route("/")
def serve_index():
    return send_from_directory(app.static_folder, "index.html")



# -------------------------------------------------------
# Health Check
# -------------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "ok",
        "message": "Diet Recommendation API is running",
        "version": "2.0"
    })


# -------------------------------------------------------
# Main Recommendation Endpoint
# -------------------------------------------------------

@app.route("/api/recommend", methods=["POST", "OPTIONS"])
def recommend():
    # Handle CORS preflight
    if request.method == "OPTIONS":
        return "", 200

    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"error": "No JSON body provided"}), 400

        # ---- Extract & validate inputs ----
        name = str(data.get("name", "User")).strip() or "User"
        age = int(data.get("age", 25))
        gender = str(data.get("gender", "Male")).strip()
        height = float(data.get("height", 170))
        weight = float(data.get("weight", 70))
        activity = str(data.get("activity", "Moderate")).strip()
        goal = str(data.get("goal", "Balanced Diet")).strip()
        food_preference = str(data.get("food_preference", "Vegetarian")).strip()
        meat_preference = data.get("meat_preference", [])
        cuisine_preference = str(data.get("cuisine_preference", "")).strip()
        health_conditions = data.get("health_conditions", [])

        # Clamp / sanitize
        age = max(10, min(age, 120))
        height = max(100.0, min(height, 250.0))
        weight = max(20.0, min(weight, 300.0))

        if gender not in ("Male", "Female"):
            gender = "Male"
        if activity not in ("Low", "Moderate", "High"):
            activity = "Moderate"
        if goal not in ("Weight Loss", "Weight Gain", "Balanced Diet"):
            goal = "Balanced Diet"
        if food_preference not in ("Vegetarian", "Non-Vegetarian"):
            food_preference = "Vegetarian"

        # ---- Run recommendation engine ----
        from recommendation import get_recommender

        recommender = get_recommender()
        result = recommender.recommend(
            age=age,
            gender=gender,
            height=height,
            weight=weight,
            activity=activity,
            goal=goal,
            food_preference=food_preference,
            meat_preference=meat_preference,
            cuisine_preference=cuisine_preference,
            health_conditions=health_conditions,
        )

        # Attach user metadata
        result["user"] = {
            "name": name,
            "age": age,
            "gender": gender,
            "height": height,
            "weight": weight,
            "activity": activity,
            "goal": goal,
            "food_preference": food_preference,
        }

        return jsonify(result)

    except Exception as e:
        tb = traceback.format_exc()
        print("[ERROR]", tb)
        return jsonify({"error": str(e), "traceback": tb}), 500


# -------------------------------------------------------
# Entry Point
# -------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("   DIET RECOMMENDATION SYSTEM - FLASK API")
    print("=" * 60)

    # Pre-load the recommendation engine at startup
    from recommendation import get_recommender

    get_recommender()

    print("\nStarting server on http://localhost:5000")
    print("Test at: http://localhost:5000/api/health")
    print("=" * 60 + "\n")

    app.run(debug=False, host="0.0.0.0", port=5000)
