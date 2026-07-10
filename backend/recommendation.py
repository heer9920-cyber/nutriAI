"""
recommendation.py
Healthy Diet Recommendation System

ML Algorithms:
  1. KNN  (NearestNeighbors)   — nutrition-based recipe matching
  2. Decision Tree              — diet-type classification for user profile
  3. TF-IDF Vectorizer          — ingredient text / content-based filtering
"""

import os
import warnings

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

warnings.filterwarnings("ignore")

from health import (
    bmi_category,
    calculate_bmi,
    calculate_bmr,
    daily_calories,
    exercise_recommendation,
    ideal_weight,
    macro_targets,
    water_intake,
)

# -------------------------------------------------------
# Paths
# -------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARCHIVE_DIR = os.path.normpath(
    os.path.join(BASE_DIR, "..", "archive (2)", "archive (1)")
)

# Nutrition feature columns
FEATURES = [
    "Calories",
    "ProteinContent",
    "FatContent",
    "CarbohydrateContent",
    "FiberContent",
    "SugarContent",
]

# Non-vegetarian ingredient keywords
NON_VEG_KEYWORDS = [
    "chicken", "fish", "beef", "mutton", "pork", "bacon", "ham",
    "turkey", "shrimp", "prawn", "crab", "lobster", "salmon",
    "tuna", "sausage", "lamb", "duck", "venison", "anchov",
    "sardine", "cod", "tilapia", "halibut", "trout", "herring",
    "mackerel", "clam", "oyster", "scallop", "mussels", "squid",
    "octopus", "pepperoni", "salami", "chorizo", "bison", "veal",
    "goat", "quail", "catfish", "perch", "snapper", "steak", "meat"
]

# Egg is debatable — treat as non-veg for this system
NON_VEG_KEYWORDS.append("egg")


# -------------------------------------------------------
# DietRecommender Class
# -------------------------------------------------------

class DietRecommender:
    """
    All-in-one recommendation engine using KNN, Decision Tree,
    and TF-IDF algorithms trained on the recipe dataset.
    """

    def __init__(self):
        self.df: pd.DataFrame = None
        self.scaler = StandardScaler()
        self.knn = None
        self.dt = None
        self.label_encoder = LabelEncoder()
        self.tfidf = TfidfVectorizer(max_features=600, stop_words="english", ngram_range=(1, 2))
        self.tfidf_matrix = None
        self.X_scaled: np.ndarray = None
        self._load_and_train()

    # ---------------------------------------------------
    # Dataset Discovery
    # ---------------------------------------------------

    def _find_dataset(self) -> str:
        """Find the best available dataset file."""
        candidates = [
            os.path.join(BASE_DIR, "healthy_diet_dataset.csv"),
            os.path.join(ARCHIVE_DIR, "healthy_diet_dataset.csv"),
            os.path.join(ARCHIVE_DIR, "diet_dataset_updated.csv"),
            os.path.join(ARCHIVE_DIR, "dataset1.csv"),
        ]
        for path in candidates:
            if os.path.exists(path):
                print(f"  Found dataset: {path}")
                return path
        raise FileNotFoundError(
            "No dataset found. Searched:\n" + "\n".join(candidates)
        )

    # ---------------------------------------------------
    # Preprocessing Helpers
    # ---------------------------------------------------

    def _detect_food_preference(self, ingredients: str, name: str = "") -> str:
        text = (str(ingredients) + " " + str(name)).lower()
        for kw in NON_VEG_KEYWORDS:
            if kw in text:
                return "Non-Vegetarian"
        return "Vegetarian"

    def _classify_diet_type(self, row) -> str:
        cal = float(row.get("Calories", 0))
        prot = float(row.get("ProteinContent", 0))
        fat = float(row.get("FatContent", 0))

        if cal <= 400 and prot >= 15 and fat <= 20:
            return "Weight Loss"
        elif cal >= 600 and prot >= 20:
            return "Weight Gain"
        else:
            return "Balanced Diet"

    def _preprocess(self, df: pd.DataFrame) -> pd.DataFrame:
        print("  Preprocessing dataset...")

        # Drop duplicates
        df = df.drop_duplicates()

        # Ensure numeric feature columns exist
        for col in FEATURES:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")
            else:
                df[col] = 0.0

        df = df.dropna(subset=FEATURES)

        # Filter extreme outliers
        df = df[(df["Calories"] > 10) & (df["Calories"] < 3000)]
        df = df[df["ProteinContent"] >= 0]

        # Ensure ingredient column exists
        if "RecipeIngredientParts" not in df.columns:
            df["RecipeIngredientParts"] = ""

        # Always recompute FoodPreference for accuracy
        print("  Detecting Vegetarian / Non-Vegetarian...")
        df["FoodPreference"] = df.apply(
            lambda row: self._detect_food_preference(row.get("RecipeIngredientParts", ""), row.get("Name", "")),
            axis=1
        )

        # Always recompute DietType
        print("  Classifying diet types...")
        df["DietType"] = df.apply(self._classify_diet_type, axis=1)

        df = df.reset_index(drop=True)

        # Print distribution
        print("\n  === Dataset Distribution ===")
        for pref in ["Vegetarian", "Non-Vegetarian"]:
            for diet in ["Weight Loss", "Weight Gain", "Balanced Diet"]:
                count = ((df["FoodPreference"] == pref) & (df["DietType"] == diet)).sum()
                print(f"    {pref} + {diet}: {count}")
        print()

        return df

    # ---------------------------------------------------
    # Load & Train
    # ---------------------------------------------------

    def _load_and_train(self):
        print("\n" + "=" * 55)
        print("  DIET RECOMMENDATION ENGINE — INITIALIZING")
        print("=" * 55)

        path = self._find_dataset()
        print(f"  Loading dataset...")
        df = pd.read_csv(path, low_memory=False)
        print(f"  Raw rows: {len(df):,}")

        # Sample large datasets to keep training fast
        if len(df) > 60_000:
            df = df.sample(n=60_000, random_state=42)
            print(f"  Sampled to 60,000 rows for efficiency")

        self.df = self._preprocess(df)
        print(f"  Final dataset: {len(self.df):,} recipes")

        self._train_models()

        print("\n  [READY] Recommendation engine ready!")
        print("=" * 55 + "\n")

    def _train_models(self):
        X = self.df[FEATURES].values
        self.X_scaled = self.scaler.fit_transform(X)

        # ----- KNN -----
        print("  Training KNN (cosine similarity)...")
        n_neighbors = min(25, len(self.df))
        self.knn = NearestNeighbors(n_neighbors=n_neighbors, metric="cosine")
        self.knn.fit(self.X_scaled)

        # ----- Decision Tree -----
        print("  Training Decision Tree (diet classifier)...")
        y = self.label_encoder.fit_transform(self.df["DietType"])
        self.dt = DecisionTreeClassifier(
            max_depth=7,
            min_samples_split=10,
            min_samples_leaf=5,
            random_state=42,
        )
        self.dt.fit(self.X_scaled, y)

        # ----- TF-IDF -----
        print("  Training TF-IDF Vectorizer (ingredient text)...")
        ingredients = self.df["RecipeIngredientParts"].fillna("").astype(str)
        self.tfidf_matrix = self.tfidf.fit_transform(ingredients)

        print("  All models trained [OK]")

    # ---------------------------------------------------
    # Nutrition Target
    # ---------------------------------------------------

    def _nutrition_target(self, goal: str, daily_cal: int) -> np.ndarray:
        """Per-meal nutrition target scaled to user's daily calorie need."""
        if goal == "Weight Loss":
            return np.array([[daily_cal * 0.25, 30, 10, 40, 10, 5]])
        elif goal == "Weight Gain":
            return np.array([[daily_cal * 0.35, 40, 20, 60, 8, 8]])
        else:
            return np.array([[daily_cal * 0.30, 25, 15, 50, 8, 6]])

    # ---------------------------------------------------
    # Index Filtering (Veg / Non-Veg + DietType)
    # ---------------------------------------------------

    def _filtered_indices(self, food_preference: str, goal: str) -> np.ndarray:
        fp_mask = self.df["FoodPreference"] == food_preference
        dt_mask = self.df["DietType"] == goal

        # Strict: both food pref AND diet type match
        strict = np.where(fp_mask & dt_mask)[0]
        if len(strict) >= 10:
            return strict

        # Relaxed: only food preference
        relaxed = np.where(fp_mask)[0]
        if len(relaxed) >= 5:
            return relaxed

        # Fallback: all
        print("  Warning: very few matches found, using full dataset fallback")
        return np.arange(len(self.df))

    # ---------------------------------------------------
    # Algorithm 1 — KNN
    # ---------------------------------------------------

    def _knn_recommend(
        self,
        filtered_idx: np.ndarray,
        target_scaled: np.ndarray,
        n: int = 5,
    ) -> pd.DataFrame:
        sub_scaled = self.X_scaled[filtered_idx]
        k = min(n, len(filtered_idx))

        local_knn = NearestNeighbors(n_neighbors=k, metric="cosine")
        local_knn.fit(sub_scaled)
        distances, local_idxs = local_knn.kneighbors(target_scaled)

        global_idxs = [filtered_idx[i] for i in local_idxs[0]]
        result = self.df.iloc[global_idxs].copy()
        result["_score"] = 1 - distances[0]  # similarity (higher = better)
        return result

    # ---------------------------------------------------
    # Algorithm 2 — Decision Tree
    # ---------------------------------------------------

    def _dt_recommend(
        self,
        filtered_idx: np.ndarray,
        goal: str,
        n: int = 5,
    ) -> pd.DataFrame:
        sub_scaled = self.X_scaled[filtered_idx]
        goal_encoded = self.label_encoder.transform([goal])[0]

        proba = self.dt.predict_proba(sub_scaled)
        if goal_encoded < proba.shape[1]:
            scores = proba[:, goal_encoded]
        else:
            scores = np.zeros(len(filtered_idx))

        top_local = np.argsort(scores)[-n:][::-1]
        global_idxs = [filtered_idx[i] for i in top_local]

        result = self.df.iloc[global_idxs].copy()
        result["_score"] = scores[top_local]
        return result

    # ---------------------------------------------------
    # Algorithm 3 — TF-IDF
    # ---------------------------------------------------

    def _tfidf_recommend(
        self,
        filtered_idx: np.ndarray,
        query_terms: list,
        n: int = 5,
    ) -> pd.DataFrame:
        query = " ".join(str(t) for t in query_terms)
        query_vec = self.tfidf.transform([query])

        sub_tfidf = self.tfidf_matrix[filtered_idx]
        sims = cosine_similarity(query_vec, sub_tfidf)[0]

        top_local = np.argsort(sims)[-n:][::-1]
        global_idxs = [filtered_idx[i] for i in top_local]

        result = self.df.iloc[global_idxs].copy()
        result["_score"] = sims[top_local]
        return result

    # ---------------------------------------------------
    # Build Query Terms for TF-IDF
    # ---------------------------------------------------

    def _build_tfidf_query(
        self,
        food_preference: str,
        goal: str,
        meat_preference: list = None,
        cuisine_preference: str = None,
    ) -> list:
        if food_preference == "Non-Vegetarian":
            terms = list(meat_preference) if meat_preference else ["chicken", "fish", "protein"]
            if cuisine_preference:
                terms.append(cuisine_preference)
            terms += ["healthy", "nutritious", "grilled", "baked"]
        else:
            terms = ["vegetable", "healthy", "plant", "grain", "legume", "bean"]
            if goal == "Weight Loss":
                terms += ["salad", "light", "low calorie", "green", "cucumber", "spinach"]
            elif goal == "Weight Gain":
                terms += ["lentil", "beans", "nuts", "hearty", "cheese", "paneer", "avocado"]
            else:
                terms += ["balanced", "whole grain", "fresh", "tofu", "mushroom"]
        return terms

    # ---------------------------------------------------
    # Convert DataFrame Slice to List of Dicts
    # ---------------------------------------------------

    def _to_list(self, df: pd.DataFrame, algo: str) -> list:
        records = []
        for _, row in df.iterrows():
            records.append({
                "name": str(row.get("Name", "Unknown Recipe")),
                "calories": round(float(row.get("Calories", 0)), 1),
                "protein": round(float(row.get("ProteinContent", 0)), 1),
                "fat": round(float(row.get("FatContent", 0)), 1),
                "carbs": round(float(row.get("CarbohydrateContent", 0)), 1),
                "fiber": round(float(row.get("FiberContent", 0)), 1),
                "sugar": round(float(row.get("SugarContent", 0)), 1),
                "ingredients": str(row.get("RecipeIngredientParts", ""))[:600],
                "instructions": str(row.get("RecipeInstructions", ""))[:1000],
                "food_preference": str(row.get("FoodPreference", "")),
                "diet_type": str(row.get("DietType", "")),
                "algorithm": algo,
                "score": round(float(row.get("_score", 0)), 4),
            })
        return records

    # ---------------------------------------------------
    # Main Recommend Entry Point
    # ---------------------------------------------------

    def recommend(
        self,
        age: int,
        gender: str,
        height: float,
        weight: float,
        activity: str,
        goal: str,
        food_preference: str,
        meat_preference: list = None,
        cuisine_preference: str = None,
        health_conditions: list = None,
    ) -> dict:

        # ---- Health Calculations ----
        bmi = calculate_bmi(weight, height)
        bmi_status = bmi_category(bmi)
        bmr = calculate_bmr(age, gender, weight, height)
        cal = daily_calories(age, gender, weight, height, activity)
        iw = ideal_weight(gender, height)
        water = water_intake(weight)
        exercise = exercise_recommendation(goal)
        macros = macro_targets(cal, goal)

        # ---- Decision Tree: predict best diet type from user nutrition profile ----
        user_nutrition = self._nutrition_target(goal, cal)
        user_nutrition_scaled = self.scaler.transform(user_nutrition)
        dt_predicted = self.label_encoder.inverse_transform(
            self.dt.predict(user_nutrition_scaled)
        )[0]

        # ---- Filter indices ----
        fidx = self._filtered_indices(food_preference, goal)

        # ---- Get nutrition target for KNN ----
        target = self._nutrition_target(goal, cal)
        target_scaled = self.scaler.transform(target)

        # ---- Run 3 algorithms ----
        knn_df = self._knn_recommend(fidx, target_scaled, n=5)
        dt_df = self._dt_recommend(fidx, goal, n=5)

        tfidf_terms = self._build_tfidf_query(
            food_preference, goal, meat_preference, cuisine_preference
        )
        tfidf_df = self._tfidf_recommend(fidx, tfidf_terms, n=5)

        return {
            "health": {
                "bmi": bmi,
                "bmi_status": bmi_status,
                "bmr": bmr,
                "daily_calories": cal,
                "ideal_weight": iw,
                "water_intake": water,
                "exercise": exercise,
                "macros": macros,
                "dt_predicted_diet": dt_predicted,
                "tfidf_query": tfidf_terms[:5],
            },
            "knn_recipes": self._to_list(knn_df, "KNN"),
            "dt_recipes": self._to_list(dt_df, "Decision Tree"),
            "tfidf_recipes": self._to_list(tfidf_df, "TF-IDF"),
        }


# -------------------------------------------------------
# Singleton Pattern
# -------------------------------------------------------

_recommender: DietRecommender = None


def get_recommender() -> DietRecommender:
    global _recommender
    if _recommender is None:
        _recommender = DietRecommender()
    return _recommender
