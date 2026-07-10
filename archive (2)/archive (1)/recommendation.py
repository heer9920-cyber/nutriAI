"""
recommendation.py

Healthy Diet Recommendation System

This module:
1. Loads processed dataset
2. Filters recipes
3. Calculates nutrition targets
4. Uses KNN (NearestNeighbors)
5. Returns Top 5 Recipes
"""

import pandas as pd
import numpy as np

from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors

from health import (
    calculate_bmi,
    bmi_category,
    calculate_bmr,
    daily_calories,
    water_intake,
    exercise_recommendation
)

# -------------------------------------------------------
# Load Dataset
# -------------------------------------------------------

print("Loading Dataset...")

df = pd.read_csv("healthy_diet_dataset.csv")

print("Dataset Loaded Successfully")

# -------------------------------------------------------
# Nutrition Features
# -------------------------------------------------------

FEATURES = [

    "Calories",
    "ProteinContent",
    "FatContent",
    "CarbohydrateContent",
    "FiberContent",
    "SugarContent"

]

# -------------------------------------------------------
# User Nutrition Target
# -------------------------------------------------------

def get_user_nutrition_target(goal, daily_calorie_need):

    """
    Generate target nutrition values
    based on user's goal.
    """

    if goal == "Weight Loss":

        calories = daily_calorie_need * 0.25

        protein = 30

        fat = 10

        carbs = 40

        fiber = 10

        sugar = 5

    elif goal == "Weight Gain":

        calories = daily_calorie_need * 0.35

        protein = 40

        fat = 20

        carbs = 60

        fiber = 8

        sugar = 8

    else:

        calories = daily_calorie_need * 0.30

        protein = 25

        fat = 15

        carbs = 50

        fiber = 8

        sugar = 6

    return pd.DataFrame([{

        "Calories": calories,

        "ProteinContent": protein,

        "FatContent": fat,

        "CarbohydrateContent": carbs,

        "FiberContent": fiber,

        "SugarContent": sugar

    }])

# -------------------------------------------------------
# Filter Dataset
# -------------------------------------------------------

def filter_dataset(goal, food_preference):

    filtered = df[

        (df["DietType"] == goal) &
        (df["FoodPreference"] == food_preference)

    ].copy()

    filtered.reset_index(drop=True, inplace=True)

    return filtered

# -------------------------------------------------------
# KNN Recommendation Engine
# -------------------------------------------------------

def recommend_diet(
    age,
    gender,
    height,
    weight,
    activity,
    goal,
    food_preference
):

    # -----------------------------
    # Calculate Health Information
    # -----------------------------

    bmi = calculate_bmi(weight, height)

    bmi_status = bmi_category(bmi)

    bmr = calculate_bmr(
        age,
        gender,
        weight,
        height
    )

    calories = daily_calories(
        age,
        gender,
        weight,
        height,
        activity
    )

    water = water_intake(weight)

    exercise = exercise_recommendation(goal)

    # -----------------------------
    # Filter Recipes
    # -----------------------------

    filtered_df = filter_dataset(
        goal,
        food_preference
    )

    if len(filtered_df) == 0:

        return {
            "Error": "No recipes found for selected options."
        }

    # -----------------------------
    # Feature Selection
    # -----------------------------

    X = filtered_df[FEATURES]

    # -----------------------------
    # Scale Data
    # -----------------------------

    scaler = StandardScaler()

    X_scaled = scaler.fit_transform(X)

    # -----------------------------
    # Train Nearest Neighbors
    # -----------------------------

    knn = NearestNeighbors(
        n_neighbors=min(5, len(filtered_df)),
        metric="cosine"
    )

    knn.fit(X_scaled)

    # -----------------------------
    # Create User Nutrition Target
    # -----------------------------

    user_target = get_user_nutrition_target(
        goal,
        calories
    )

    user_scaled = scaler.transform(user_target)

    # -----------------------------
    # Find Nearest Recipes
    # -----------------------------

    distances, indices = knn.kneighbors(user_scaled)

    recommendations = filtered_df.iloc[
        indices[0]
    ]

    # -----------------------------
    # Health Report
    # -----------------------------

    report = {

        "BMI": bmi,

        "BMI Status": bmi_status,

        "BMR": bmr,

        "Daily Calories": calories,

        "Water Intake": water,

        "Exercise": exercise,

        "Recipes": recommendations

    }

    return report


# -------------------------------------------------------
# Display Recommendation Report
# -------------------------------------------------------

def print_report(report):

    if "Error" in report:
        print(report["Error"])
        return

    print("\n" + "=" * 60)
    print("           HEALTHY DIET RECOMMENDATION REPORT")
    print("=" * 60)

    print(f"BMI               : {report['BMI']}")
    print(f"BMI Status        : {report['BMI Status']}")
    print(f"BMR               : {report['BMR']} kcal/day")
    print(f"Daily Calories    : {report['Daily Calories']} kcal")
    print(f"Water Intake      : {report['Water Intake']} Litres/day")
    print(f"Exercise          : {report['Exercise']}")

    print("\n")
    print("=" * 60)
    print("TOP 5 RECOMMENDED RECIPES")
    print("=" * 60)

    recipes = report["Recipes"]

    for i, (_, row) in enumerate(recipes.iterrows(), start=1):

        print(f"\nRecipe {i}")
        print("-" * 40)

        print("Name :", row["Name"])
        print("Calories :", round(row["Calories"], 2))
        print("Protein :", round(row["ProteinContent"], 2), "g")
        print("Fat :", round(row["FatContent"], 2), "g")
        print("Carbohydrates :", round(row["CarbohydrateContent"], 2), "g")
        print("Fiber :", round(row["FiberContent"], 2), "g")
        print("Sugar :", round(row["SugarContent"], 2), "g")
        print("Food Preference :", row["FoodPreference"])
        print("Diet Type :", row["DietType"])

        print("\nIngredients:")
        print(row["RecipeIngredientParts"])

        print("\nInstructions:")
        print(row["RecipeInstructions"][:500], "...")


# -------------------------------------------------------
# Testing
# -------------------------------------------------------

if __name__ == "__main__":

    report = recommend_diet(

        age=22,

        gender="Male",

        height=170,

        weight=70,

        activity="Moderate",

        goal="Weight Loss",

        food_preference="Vegetarian"

    )

    print_report(report)