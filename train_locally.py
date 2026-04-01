import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import joblib

# 1. Load data
df = pd.read_csv('master_training_data.csv')

# 2. Setup Features and Labels
X = df.drop('label', axis=1)
y = df['label']

# 3. Train/Test Split (Proves to judges it works on unseen data)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Train the Model
print("Training Random Forest (300 Trees, Depth 6)...")
model = RandomForestClassifier(n_estimators=300, max_depth=6, random_state=42)
model.fit(X_train, y_train)

# 5. Evaluate
print("\n--- PERFORMANCE ON TEST DATA ---")
y_pred = model.predict(X_test)
print(confusion_matrix(y_test, y_pred))
print(classification_report(y_test, y_pred))

# 6. Save the Brain
joblib.dump(model, 'sentinel_model.pkl')
print("\n[SUCCESS] sentinel_model.pkl generated and ready for demo!")