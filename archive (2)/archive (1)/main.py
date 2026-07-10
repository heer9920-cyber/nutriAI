"""
main.py

Healthy Diet Recommendation System
Main Program
"""

from recommendation import recommend_diet, print_report


def main():

    print("=" * 60)
    print("      HEALTHY DIET RECOMMENDATION SYSTEM")
    print("=" * 60)

    # -------------------------------
    # User Details
    # -------------------------------

    name = input("Enter Your Name: ")

    age = int(input("Enter Age: "))

    gender = input("Enter Gender (Male/Female): ").strip().title()

    height = float(input("Enter Height (cm): "))

    weight = float(input("Enter Weight (kg): "))

    print("\nActivity Level")
    print("1. Low")
    print("2. Moderate")
    print("3. High")

    activity_choice = input("Choose (1-3): ")

    if activity_choice == "1":
        activity = "Low"

    elif activity_choice == "2":
        activity = "Moderate"

    else:
        activity = "High"

    print("\nGoal")
    print("1. Weight Loss")
    print("2. Weight Gain")
    print("3. Balanced Diet")

    goal_choice = input("Choose (1-3): ")

    if goal_choice == "1":
        goal = "Weight Loss"

    elif goal_choice == "2":
        goal = "Weight Gain"

    else:
        goal = "Balanced Diet"

    print("\nFood Preference")
    print("1. Vegetarian")
    print("2. Non-Vegetarian")

    food_choice = input("Choose (1-2): ")

    if food_choice == "1":
        food = "Vegetarian"

    else:
        food = "Non-Vegetarian"

    print("\nGenerating Recommendation...\n")

    report = recommend_diet(

        age=age,

        gender=gender,

        height=height,

        weight=weight,

        activity=activity,

        goal=goal,

        food_preference=food

    )

    print("\nWelcome,", name)

    print_report(report)


if __name__ == "__main__":
    main()