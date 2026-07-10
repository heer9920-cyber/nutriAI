"""
preprocessing.py

This file performs:
1. Load dataset
2. Data cleaning
3. Veg/Non-Veg classification
4. Diet Type classification
5. Feature Scaling
6. Save processed dataset and scaler
"""

import pandas as pd
import joblib

from sklearn.preprocessing import StandardScaler

# -------------------------------------------------
# Load Dataset
# -------------------------------------------------

print("Loading Dataset...")

df = pd.read_csv("dataset1.csv")

print("Dataset Loaded Successfully!")
print("Shape :", df.shape)


# -------------------------------------------------
# Remove Duplicate Recipes
# -------------------------------------------------

df.drop_duplicates(inplace=True)

print("Duplicates Removed")


# -------------------------------------------------
# Remove Missing Values
# -------------------------------------------------

df.dropna(inplace=True)

print("Missing Values Removed")


# -------------------------------------------------
# Detect Vegetarian / Non-Vegetarian
# -------------------------------------------------

non_veg_keywords = [

    "chicken",
    "fish",
    "egg",
    "beef",
    "mutton",
    "pork",
    "bacon",
    "ham",
    "turkey",
    "shrimp",
    "prawn",
    "crab",
    "lobster",
    "salmon",
    "tuna",
    "sausage"

]


def detect_food_preference(ingredients):

    ingredients = str(ingredients).lower()

    for item in non_veg_keywords:

        if item in ingredients:

            return "Non-Vegetarian"

    return "Vegetarian"


df["FoodPreference"] = df["RecipeIngredientParts"].apply(
    detect_food_preference
)

print("Food Preference Column Added")


# -------------------------------------------------
# Diet Type Classification
# -------------------------------------------------

def classify_diet(row):

    calories = row["Calories"]
    protein = row["ProteinContent"]
    fat = row["FatContent"]

    if calories <= 400 and protein >= 15 and fat <= 20:

        return "Weight Loss"

    elif calories >= 600 and protein >= 20:

        return "Weight Gain"

    else:

        return "Balanced Diet"


df["DietType"] = df.apply(classify_diet, axis=1)

print("Diet Type Column Added")


# -------------------------------------------------
# Select ML Features
# -------------------------------------------------

features = [

    "Calories",
    "ProteinContent",
    "FatContent",
    "CarbohydrateContent",
    "FiberContent",
    "SugarContent"

]

X = df[features]


# -------------------------------------------------
# Feature Scaling
# -------------------------------------------------

scaler = StandardScaler()

X_scaled = scaler.fit_transform(X)

print("Scaling Completed")


# -------------------------------------------------
# Save Scaler
# -------------------------------------------------

joblib.dump(
    scaler,
    "scaler.pkl"
)

print("Scaler Saved")


# -------------------------------------------------
# Save Processed Dataset
# -------------------------------------------------

df.to_csv(
    "healthy_diet_dataset.csv",
    index=False
)

print("Processed Dataset Saved")


# -------------------------------------------------
# Display Summary
# -------------------------------------------------

print("\n")
print("=" * 50)

print("Preprocessing Completed Successfully")

print("=" * 50)

print("Final Dataset Shape :", df.shape)

print("Food Preference Counts")

print(df["FoodPreference"].value_counts())

print("\nDiet Type Counts")

print(df["DietType"].value_counts())

print("=" * 50)