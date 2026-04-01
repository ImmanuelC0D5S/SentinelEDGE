import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib

# 1. LOAD THE TRAINING DATA
print("Loading Training Data...")
train_normal = pd.read_csv('NORMAL_train.csv')
train_overload = pd.read_csv('OVERLOAD_train.csv')
train_wiring = pd.read_csv('WIRING_FAULT_train.csv')

# Add labels
train_normal['label'] = 0
train_overload['label'] = 1
train_wiring['label'] = 2

# Combine into one training set
train_df = pd.concat([train_normal, train_overload, train_wiring])
X_train = train_df.drop(['label', 'timestamp'], axis=1)
y_train = train_df['label']

# 2. LOAD THE TESTING DATA (The "Unseen" data)
print("Loading Testing Data...")
test_normal = pd.read_csv('NORMAL_test.csv')
test_overload = pd.read_csv('OVERLOAD_test.csv')
test_wiring = pd.read_csv('WIRING_FAULT_test.csv')

test_normal['label'] = 0
test_overload['label'] = 1
test_wiring['label'] = 2

test_df = pd.concat([test_normal, test_overload, test_wiring])
X_test = test_df.drop(['label', 'timestamp'], axis=1)
y_test = test_df['label']

# 3. TRAIN THE RANDOM FOREST
print("Training Random Forest (300 trees)...")
model = RandomForestClassifier(n_estimators=300, max_depth=10, random_state=42)
model.fit(X_train, y_train)

# 4. EVALUATE
print("\n" + "="*30)
print("EVALUATION RESULTS")
print("="*30)

y_pred = model.predict(X_test)

print(f"Overall Accuracy: {accuracy_score(y_test, y_pred) * 100:.2f}%")
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nDetailed Classification Report:")
# 0 = Normal, 1 = Overload, 2 = Wiring Fault
target_names = ['NORMAL', 'OVERLOAD', 'WIRING_FAULT']
print(classification_report(y_test, y_pred, target_names=target_names))

# 5. SAVE THE BRAIN FOR LATER
joblib.dump(model, 'sentinel_model.pkl')
print("\nSUCCESS: Model saved as 'sentinel_model.pkl'")