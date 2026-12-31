import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
import pickle
import os

# 1. Realistic Synthetic Dataset তৈরি করা (৫০০ জন স্টুডেন্টের ডেটা)
np.random.seed(42)
n_samples = 500

study_hours = np.random.uniform(1, 10, n_samples)          # প্রতিদিন ১ থেকে ১০ ঘণ্টা
attendance = np.random.uniform(50, 100, n_samples)         # ৫০% থেকে ১০০% অ্যাটেনডেন্স
previous_score = np.random.uniform(40, 95, n_samples)      # আগের পরীক্ষার স্কোর (৪০-৯৫)

# টার্গেট ফাইনাল স্কোর (বাস্তবসম্মত ওয়েট + সামান্য নয়েজ)
noise = np.random.normal(0, 3, n_samples)
final_score = (
    0.35 * previous_score
    + 3.5 * study_hours
    + 0.30 * attendance
    + noise
)
final_score = np.clip(final_score, 0, 100)  # স্কোর ০ থেকে ১০০-এর মধ্যে রাখা

df = pd.DataFrame({
    "study_hours": np.round(study_hours, 2),
    "attendance": np.round(attendance, 2),
    "previous_score": np.round(previous_score, 2),
    "final_score": np.round(final_score, 2),
})

# 2. Features (X) এবং Target (y) আলাদা করা
X = df[["study_hours", "attendance", "previous_score"]]
y = df["final_score"]

# 3. Train-Test Split (80% train, 20% test)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 4. Model Training
model = LinearRegression()
model.fit(X_train, y_train)

# 5. Evaluation
y_pred = model.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print("=== Model Evaluation ===")
print(f"Mean Absolute Error (MAE): {mae:.2f}")
print(f"R² Score: {r2:.4f}")

# 6. মডেল সেভ করা
os.makedirs("ml_model", exist_ok=True)
model_path = os.path.join("ml_model", "model.pkl")
with open(model_path, "wb") as f:
    pickle.dump(model, f)

print(f"Model saved successfully at: {model_path}")