import pandas as pd
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

# -------------------------------
# LOAD DATASET
# -------------------------------
df = pd.read_csv("../dataset/hereditary_crc_dataset.csv")

print("\n📊 DATASET COLUMNS:\n", df.columns)

# -------------------------------
# FINAL RISK CREATION LOGIC
# -------------------------------
def create_risk(row):
    score = 0

    # -------------------------------
    # GENETIC (VERY STRONG)
    # -------------------------------
    genes = ['MLH1', 'MSH2', 'MSH6', 'PMS2', 'APC']

    for g in genes:
        if row.get(g, 0) > 0.7:
            score += 4

    # -------------------------------
    # FAMILY COUNT (STRONG)
    # -------------------------------
    family = row.get('Family_CRC_Count', 0)

    if family >= 5:
        score += 6
    elif family >= 3:
        score += 4
    elif family >= 1:
        score += 2

    # -------------------------------
    # FAMILY AGE-BASED RISK (FIXED 🔥)
    # -------------------------------
    family_members = [
        'Father_CRC_Age', 'Mother_CRC_Age',
        'PGF', 'PGM', 'MGF', 'MGM',
        'GGF1', 'GGM1', 'GGF2', 'GGM2'
    ]

    for member in family_members:
        age = row.get(member, 0)

        if age > 0:
            if age < 50:
                score += 3   # early cancer → high risk
            elif age < 60:
                score += 2
            else:
                score += 1

    # -------------------------------
    # AGE
    # -------------------------------
    age = row.get('Age', 0)

    if age > 60:
        score += 3
    elif age > 45:
        score += 2

    # -------------------------------
    # LIFESTYLE
    # -------------------------------
    if row.get('Smoking_Years', 0) > 10:
        score += 2

    if row.get('Alcohol_Units', 0) > 3:
        score += 2

    if row.get('BMI', 0) > 30:
        score += 2

    # -------------------------------
    # FINAL CLASSIFICATION (BALANCED)
    # -------------------------------
    if score <= 8:
        return 0   # Low
    elif score <= 15:
        return 1   # Medium
    else:
        return 2   # High


# Apply risk
df['Risk'] = df.apply(create_risk, axis=1)

# -------------------------------
# CHECK DISTRIBUTION
# -------------------------------
print("\n📊 Risk Distribution:\n")
print(df['Risk'].value_counts())

# -------------------------------
# FEATURES & TARGET
# -------------------------------
X = df.drop(columns=['Risk'])
y = df['Risk']

# Save column order
pickle.dump(X.columns.tolist(), open("columns.pkl", "wb"))

# -------------------------------
# STRATIFIED SPLIT
# -------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

# -------------------------------
# ANTI-OVERFITTING MODEL
# -------------------------------
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=5,
    min_samples_split=10,
    min_samples_leaf=5,
    class_weight="balanced",
    random_state=42
)

model.fit(X_train, y_train)

# -------------------------------
# EVALUATION
# -------------------------------
y_pred = model.predict(X_test)

print("\n📊 Classification Report:\n")
print(classification_report(y_test, y_pred))

# -------------------------------
# SAVE MODEL
# -------------------------------
pickle.dump(model, open("model.pkl", "wb"))

print("\n✅ MODEL TRAINED SUCCESSFULLY!")