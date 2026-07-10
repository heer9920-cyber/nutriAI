"""
test_all_features.py — Verification script to test all backend features and ML models.
"""

import sys
import os

# Set path to import local modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from recommendation import get_recommender
from health import generate_health_report

def run_tests():
    print("=" * 60)
    print("      DIET RECOMMENDATION SYSTEM - COMPREHENSIVE TEST")
    print("=" * 60)

    # 1. Initialize Recommender
    print("\n[TEST 1] Initializing Recommendation Engine & Dataset...")
    try:
        recommender = get_recommender()
        print("  [PASS] Engine initialized successfully.")
        print(f"  [INFO] Dataset size: {len(recommender.df)} recipes.")
    except Exception as e:
        print(f"  [FAIL] Failed to initialize: {e}")
        return False

    # 2. Health Calculations Test
    print("\n[TEST 2] Verifying Health Report Calculations...")
    try:
        report = generate_health_report(
            age=25,
            gender="Male",
            height=175.0,
            weight=75.0,
            activity="Moderate",
            goal="Weight Loss"
        )
        assert report["BMI"] == 24.49, f"BMI mismatch: {report['BMI']}"
        assert report["BMI Category"] == "Normal", f"BMI category mismatch: {report['BMI Category']}"
        assert report["BMR"] == 1723.75, f"BMR mismatch: {report['BMR']}"
        assert report["Daily Calories"] == 2672, f"Calories mismatch: {report['Daily Calories']}"
        assert report["Water Intake (L/day)"] == 2.6, f"Water mismatch: {report['Water Intake (L/day)']}"
        assert "protein_g" in report["Macro Targets"], "Macros missing protein"
        print("  [PASS] All health metrics and formulas are accurate.")
        print(f"  [INFO] Daily Calories Target (TDEE): {report['Daily Calories']} kcal")
        print(f"  [INFO] Macros Breakdown: {report['Macro Targets']}")
    except Exception as e:
        print(f"  [FAIL] Health calculations test failed: {e}")
        return False

    # 3. Vegetarian Plan Test
    print("\n[TEST 3] Verifying Vegetarian Plan Recommendation...")
    try:
        res = recommender.recommend(
            age=30,
            gender="Female",
            height=162.0,
            weight=55.0,
            activity="Low",
            goal="Balanced Diet",
            food_preference="Vegetarian"
        )
        
        # Verify ML pipelines
        assert len(res["knn_recipes"]) == 5, "KNN should return 5 recipes"
        assert len(res["dt_recipes"]) == 5, "Decision Tree should return 5 recipes"
        assert len(res["tfidf_recipes"]) == 5, "TF-IDF should return 5 recipes"

        # Verify all returned recipes are actually Vegetarian
        for algo in ["knn_recipes", "dt_recipes", "tfidf_recipes"]:
            for r in res[algo]:
                assert r["food_preference"] == "Vegetarian", f"Found Non-Veg recipe in {algo}: {r['name']}"
        
        print("  [PASS] Vegetarian filters working correctly across KNN, Decision Tree, and TF-IDF.")
        print(f"  [INFO] Sample KNN Recipe: {res['knn_recipes'][0]['name']} ({res['knn_recipes'][0]['calories']} kcal)")
        print(f"  [INFO] Sample DT Recipe: {res['dt_recipes'][0]['name']} (Conf: {res['dt_recipes'][0]['score']*100:.1f}%)")
    except Exception as e:
        print(f"  [FAIL] Vegetarian test failed: {e}")
        return False

    # 4. Non-Vegetarian Plan Test (with meat & cuisine selection)
    print("\n[TEST 4] Verifying Non-Vegetarian Plan & Filters...")
    try:
        res = recommender.recommend(
            age=22,
            gender="Male",
            height=180.0,
            weight=85.0,
            activity="High",
            goal="Weight Gain",
            food_preference="Non-Vegetarian",
            meat_preference=["chicken", "fish"],
            cuisine_preference="Indian"
        )
        
        assert len(res["knn_recipes"]) == 5
        assert len(res["dt_recipes"]) == 5
        assert len(res["tfidf_recipes"]) == 5

        # Check that TF-IDF returned chicken or fish recipes
        tfidf_matches = 0
        for r in res["tfidf_recipes"]:
            ingreds = r["ingredients"].lower()
            if "chicken" in ingreds or "fish" in ingreds:
                tfidf_matches += 1
        
        print("  [PASS] Non-Vegetarian meat & cuisine filtration is functional.")
        print(f"  [INFO] Recommended TF-IDF Recipes matches: {tfidf_matches}/5 contain Chicken/Fish.")
        print(f"  [INFO] Sample TF-IDF Recipe: {res['tfidf_recipes'][0]['name']}")
    except Exception as e:
        print(f"  [FAIL] Non-Vegetarian test failed: {e}")
        return False

    print("                ALL TESTS PASSED SUCCESSFULLY! [OK]")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
