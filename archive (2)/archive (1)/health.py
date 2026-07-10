"""
health.py
Contains all health-related calculation functions
"""

# -------------------------------
# BMI Calculation
# -------------------------------

def calculate_bmi(weight, height):
    """
    Calculate BMI

    Parameters:
        weight (float): Weight in kilograms
        height (float): Height in centimeters

    Returns:
        float: BMI rounded to 2 decimal places
    """

    height = height / 100

    bmi = weight / (height ** 2)

    return round(bmi, 2)


# -------------------------------
# BMI Category
# -------------------------------

def bmi_category(bmi):
    """
    Return BMI category
    """

    if bmi < 18.5:
        return "Underweight"

    elif bmi < 25:
        return "Normal"

    elif bmi < 30:
        return "Overweight"

    else:
        return "Obese"


# -------------------------------
# Basal Metabolic Rate (BMR)
# -------------------------------

def calculate_bmr(age, gender, weight, height):
    """
    Calculate BMR using Mifflin-St Jeor Equation

    Parameters:
        age (int)
        gender (str): Male/Female
        weight (float): kg
        height (float): cm

    Returns:
        float
    """

    gender = gender.lower()

    if gender == "male":

        bmr = (
            (10 * weight)
            + (6.25 * height)
            - (5 * age)
            + 5
        )

    else:

        bmr = (
            (10 * weight)
            + (6.25 * height)
            - (5 * age)
            - 161
        )

    return round(bmr, 2)


# -------------------------------
# Daily Calorie Requirement
# -------------------------------

activity_multiplier = {

    "Low": 1.2,

    "Moderate": 1.55,

    "High": 1.725

}


def daily_calories(age, gender, weight, height, activity):
    """
    Calculate daily calories
    """

    bmr = calculate_bmr(age, gender, weight, height)

    calories = bmr * activity_multiplier[activity]

    return round(calories)


# -------------------------------
# Water Intake
# -------------------------------

def water_intake(weight):
    """
    Daily water intake in litres
    """

    water = weight * 0.035

    return round(water, 1)


# -------------------------------
# Exercise Recommendation
# -------------------------------

def exercise_recommendation(goal):
    """
    Recommend exercise based on user goal
    """

    goal = goal.lower()

    if goal == "weight loss":

        return (
            "45 minutes brisk walking, jogging, "
            "cycling or cardio exercises."
        )

    elif goal == "weight gain":

        return (
            "Strength training 4-5 days/week "
            "with compound exercises."
        )

    elif goal == "balanced diet":

        return (
            "30 minutes walking, yoga or light "
            "strength training."
        )

    else:

        return (
            "Stay active for at least "
            "30 minutes daily."
        )


# -------------------------------
# Complete Health Report
# -------------------------------

def generate_health_report(
        age,
        gender,
        height,
        weight,
        activity,
        goal):
    """
    Generate complete health report
    """

    bmi = calculate_bmi(weight, height)

    report = {

        "BMI": bmi,

        "BMI Category": bmi_category(bmi),

        "BMR": calculate_bmr(
            age,
            gender,
            weight,
            height
        ),

        "Daily Calories": daily_calories(
            age,
            gender,
            weight,
            height,
            activity
        ),

        "Water Intake (L/day)": water_intake(weight),

        "Exercise": exercise_recommendation(goal)

    }

    return report


# -------------------------------
# Testing
# -------------------------------

if __name__ == "__main__":

    report = generate_health_report(
        age=22,
        gender="Male",
        height=170,
        weight=70,
        activity="Moderate",
        goal="Weight Loss"
    )

    print("\n===== HEALTH REPORT =====\n")

    for key, value in report.items():
        print(f"{key}: {value}")