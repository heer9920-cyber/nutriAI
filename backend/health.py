"""
health.py
Contains all health-related calculation functions for the Diet Recommendation System.
"""


# -------------------------------------------------------
# BMI Calculation
# -------------------------------------------------------

def calculate_bmi(weight: float, height: float) -> float:
    """
    Calculate BMI (Body Mass Index).

    Parameters:
        weight (float): Weight in kilograms
        height (float): Height in centimeters

    Returns:
        float: BMI rounded to 2 decimal places
    """
    height_m = height / 100
    bmi = weight / (height_m ** 2)
    return round(bmi, 2)


# -------------------------------------------------------
# BMI Category
# -------------------------------------------------------

def bmi_category(bmi: float) -> str:
    """Return BMI category label."""
    if bmi < 16:
        return "Severely Underweight"
    elif bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    elif bmi < 35:
        return "Obese"
    else:
        return "Severely Obese"


# -------------------------------------------------------
# Ideal Weight (Devine Formula)
# -------------------------------------------------------

def ideal_weight(gender: str, height: float) -> float:
    """
    Calculate ideal body weight using Devine formula.

    Parameters:
        gender (str): 'Male' or 'Female'
        height (float): Height in cm

    Returns:
        float: Ideal weight in kg
    """
    height_inches = height / 2.54
    extra_inches = max(0, height_inches - 60)
    if gender.lower() == "male":
        iw = 50 + (2.3 * extra_inches)
    else:
        iw = 45.5 + (2.3 * extra_inches)
    return round(iw, 1)


# -------------------------------------------------------
# Basal Metabolic Rate (BMR) — Mifflin-St Jeor
# -------------------------------------------------------

def calculate_bmr(age: int, gender: str, weight: float, height: float) -> float:
    """
    Calculate BMR using Mifflin-St Jeor Equation.

    Parameters:
        age (int): Age in years
        gender (str): 'Male' or 'Female'
        weight (float): Weight in kg
        height (float): Height in cm

    Returns:
        float: BMR in kcal/day
    """
    gender = gender.lower()
    if gender == "male":
        bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
    else:
        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161
    return round(bmr, 2)


# -------------------------------------------------------
# Daily Calorie Requirement (TDEE)
# -------------------------------------------------------

ACTIVITY_MULTIPLIER = {
    "Low": 1.2,          # Sedentary
    "Moderate": 1.55,    # Lightly to moderately active
    "High": 1.725        # Very active
}


def daily_calories(age: int, gender: str, weight: float, height: float, activity: str) -> int:
    """
    Calculate Total Daily Energy Expenditure (TDEE).
    """
    bmr = calculate_bmr(age, gender, weight, height)
    multiplier = ACTIVITY_MULTIPLIER.get(activity, 1.55)
    return round(bmr * multiplier)


# -------------------------------------------------------
# Macro Targets
# -------------------------------------------------------

def macro_targets(daily_cal: int, goal: str) -> dict:
    """
    Return daily macro targets in grams based on goal.
    """
    if goal == "Weight Loss":
        protein_cal = daily_cal * 0.35
        carb_cal = daily_cal * 0.35
        fat_cal = daily_cal * 0.30
    elif goal == "Weight Gain":
        protein_cal = daily_cal * 0.25
        carb_cal = daily_cal * 0.50
        fat_cal = daily_cal * 0.25
    else:  # Balanced Diet
        protein_cal = daily_cal * 0.30
        carb_cal = daily_cal * 0.40
        fat_cal = daily_cal * 0.30

    return {
        "protein_g": round(protein_cal / 4),
        "carbs_g": round(carb_cal / 4),
        "fat_g": round(fat_cal / 9),
    }


# -------------------------------------------------------
# Water Intake
# -------------------------------------------------------

def water_intake(weight: float) -> float:
    """Daily water intake in litres (0.035 L per kg)."""
    return round(weight * 0.035, 1)


# -------------------------------------------------------
# Exercise Recommendation
# -------------------------------------------------------

def exercise_recommendation(goal: str) -> str:
    """Recommend exercise routine based on user goal."""
    goal_lower = goal.lower()

    if goal_lower == "weight loss":
        return (
            "🏃 45–60 min cardio (brisk walking, jogging, cycling) 5 days/week. "
            "Add 2 days of strength training for muscle retention."
        )
    elif goal_lower == "weight gain":
        return (
            "💪 Strength training 4–5 days/week focusing on compound lifts "
            "(squats, deadlifts, bench press). 15–20 min light cardio on rest days."
        )
    elif goal_lower == "balanced diet":
        return (
            "⚖️ 30 min moderate exercise daily — yoga, walking, or light strength training. "
            "Stay active throughout the day."
        )
    else:
        return "🏃 Stay active for at least 30 minutes daily."


# -------------------------------------------------------
# Complete Health Report
# -------------------------------------------------------

def generate_health_report(age: int, gender: str, height: float, weight: float,
                            activity: str, goal: str) -> dict:
    """Generate a comprehensive health report for the user."""
    bmi = calculate_bmi(weight, height)
    cal = daily_calories(age, gender, weight, height, activity)

    return {
        "BMI": bmi,
        "BMI Category": bmi_category(bmi),
        "Ideal Weight (kg)": ideal_weight(gender, height),
        "BMR": calculate_bmr(age, gender, weight, height),
        "Daily Calories": cal,
        "Macro Targets": macro_targets(cal, goal),
        "Water Intake (L/day)": water_intake(weight),
        "Exercise": exercise_recommendation(goal),
    }


# -------------------------------------------------------
# Testing
# -------------------------------------------------------

if __name__ == "__main__":
    report = generate_health_report(
        age=22, gender="Male", height=170, weight=70,
        activity="Moderate", goal="Weight Loss"
    )
    print("\n===== HEALTH REPORT =====\n")
    for key, value in report.items():
        print(f"{key}: {value}")
