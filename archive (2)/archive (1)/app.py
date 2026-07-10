import streamlit as st
from recommendation import recommend_diet

# -------------------------------
# Page Configuration
# -------------------------------

st.set_page_config(
    page_title="Healthy Diet Recommendation System",
    page_icon="🥗",
    layout="wide"
)

# -------------------------------
# Title
# -------------------------------

st.title("🥗 Healthy Diet Recommendation System")

st.write("### Get personalized healthy food recommendations based on your health profile.")

st.divider()

# -------------------------------
# Sidebar
# -------------------------------

st.sidebar.title("User Details")

name = st.sidebar.text_input("Name")

age = st.sidebar.number_input(
    "Age",
    min_value=10,
    max_value=100,
    value=22
)

gender = st.sidebar.selectbox(
    "Gender",
    ["Male", "Female"]
)

height = st.sidebar.number_input(
    "Height (cm)",
    min_value=100,
    max_value=250,
    value=170
)

weight = st.sidebar.number_input(
    "Weight (kg)",
    min_value=20,
    max_value=200,
    value=70
)

activity = st.sidebar.selectbox(
    "Activity Level",
    ["Low", "Moderate", "High"]
)

goal = st.sidebar.selectbox(
    "Goal",
    [
        "Weight Loss",
        "Weight Gain",
        "Balanced Diet"
    ]
)

food_preference = st.sidebar.radio(
    "Food Preference",
    [
        "Vegetarian",
        "Non-Vegetarian"
    ]
)

# ---------------------------------------
# Generate Recommendation
# ---------------------------------------
generate = st.sidebar.button("Generate Recommendation")
if generate:

    if name.strip() == "":
        st.warning("Please enter your name.")
        st.stop()

    with st.spinner("Generating your personalized diet plan..."):

        try:

            report = recommend_diet(
                age=age,
                gender=gender,
                height=height,
                weight=weight,
                activity=activity,
                goal=goal,
                food_preference=food_preference
            )

            # Check if recommendation function returned an error
            if "Error" in report:
                st.error(report["Error"])
                st.stop()

            st.success(f"Welcome, {name}!")

            st.header("📊 Health Report")

            col1, col2, col3 = st.columns(3)

            col1.metric("BMI", report["BMI"])
            col2.metric("BMI Status", report["BMI Status"])
            col3.metric("BMR", f"{report['BMR']} kcal")

            col1, col2, col3 = st.columns(3)

            col1.metric("Daily Calories", report["Daily Calories"])
            col2.metric("Water Intake", f"{report['Water Intake']} L")
            col3.metric("Goal", goal)

            st.info(report["Exercise"])

            st.divider()

            st.header("🥗 Top Recommended Recipes")

            recipes = report["Recipes"]

            for i, (_, row) in enumerate(recipes.iterrows(), start=1):

                with st.expander(f"{i}. {row['Name']}"):

                    st.subheader("Nutrition")

                    c1, c2, c3 = st.columns(3)

                    c1.metric("Calories", f"{row['Calories']:.2f}")
                    c2.metric("Protein", f"{row['ProteinContent']:.2f} g")
                    c3.metric("Fat", f"{row['FatContent']:.2f} g")

                    c1, c2, c3 = st.columns(3)

                    c1.metric("Carbohydrates", f"{row['CarbohydrateContent']:.2f} g")
                    c2.metric("Fiber", f"{row['FiberContent']:.2f} g")
                    c3.metric("Sugar", f"{row['SugarContent']:.2f} g")

                    st.subheader("Ingredients")
                    st.write(row["RecipeIngredientParts"])

                    st.subheader("Instructions")
                    st.write(row["RecipeInstructions"])

        except Exception as e:

            st.error("An error occurred while generating recommendations.")
            st.exception(e)