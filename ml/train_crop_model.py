import pandas as pd
import numpy as np
import joblib
import json
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import r2_score, mean_absolute_error, root_mean_squared_error

# 1. Load Dataset from parent directory or local
ml_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(ml_dir)
dataset_path = os.path.join(project_root, 'crop_ai_training_dataset.csv')

if not os.path.exists(dataset_path):
    dataset_path = 'crop_ai_training_dataset.csv'

print(f"Loading dataset from: {dataset_path}")
df = pd.read_csv(dataset_path)

# 2. Feature Engineering
df['Planted_Date'] = pd.to_datetime(df['Planted_Date'])
df['Expected_Harvest_Date'] = pd.to_datetime(df['Expected_Harvest_Date'])
df['Duration_Days'] = (df['Expected_Harvest_Date'] - df['Planted_Date']).dt.days

# Feature list
X_raw = df[['Crop', 'Planted_Quantity_Hectares', 'Duration_Days']].copy()
# One-hot encode Crop feature
X = pd.get_dummies(X_raw, columns=['Crop'], drop_first=False)
feature_names = list(X.columns)

targets = [
    'Expected_Yield_Tons',
    'Surplus_Quantity_Tons',
    'Expected_Profit_Main_INR',
    'Expected_Profit_Surplus_INR'
]

models = {}
metrics_summary = {}

print("\n--- Training Gradient Boosting Models ---")
for target in targets:
    y = df[target]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    gb = GradientBoostingRegressor(
        n_estimators=150,
        learning_rate=0.1,
        max_depth=4,
        min_samples_split=4,
        random_state=42
    )
    gb.fit(X_train, y_train)
    
    preds = gb.predict(X_test)
    r2 = r2_score(y_test, preds)
    mae = mean_absolute_error(y_test, preds)
    rmse = root_mean_squared_error(y_test, preds)
    
    models[target] = gb
    metrics_summary[target] = {
        'r2_score': round(float(r2), 4),
        'mae': round(float(mae), 2),
        'rmse': round(float(rmse), 2)
    }
    print(f"Target: {target:30s} | R²: {r2:.4f} | MAE: {mae:10.2f} | RMSE: {rmse:10.2f}")

# 3. Save Joblib Model Bundle & Feature Names into ml/ directory
model_bundle = {
    'models': models,
    'feature_names': feature_names,
    'crops': df['Crop'].unique().tolist(),
    'metrics': metrics_summary
}

joblib_path = os.path.join(ml_dir, 'crop_gradient_boosting_model.joblib')
joblib.dump(model_bundle, joblib_path)
print(f"\nTrained Gradient Boosting model saved to: {joblib_path}")

# Also save a copy as gb_models.joblib for compatibility
joblib_compat_path = os.path.join(ml_dir, 'gb_models.joblib')
joblib.dump(model_bundle, joblib_compat_path)

# 4. Export JSON Metadata
crop_stats = {}
for crop, g in df.groupby('Crop'):
    crop_stats[crop] = {
        'avg_duration_days': int(round((pd.to_datetime(g['Expected_Harvest_Date']) - pd.to_datetime(g['Planted_Date'])).dt.days.mean())),
        'yield_per_hectare': float(round((g['Expected_Yield_Tons'] / g['Planted_Quantity_Hectares']).mean(), 4)),
        'surplus_per_hectare': float(round((g['Surplus_Quantity_Tons'] / g['Planted_Quantity_Hectares']).mean(), 4)),
        'profit_main_per_hectare': float(round((g['Expected_Profit_Main_INR'] / g['Planted_Quantity_Hectares']).mean(), 2)),
        'profit_surplus_per_hectare': float(round((g['Expected_Profit_Surplus_INR'] / g['Planted_Quantity_Hectares']).mean(), 2)),
        'surplus_item': g['Surplus_Item'].iloc[0]
    }

json_metadata = {
    'algorithm': 'GradientBoostingRegressor',
    'n_estimators': 150,
    'max_depth': 4,
    'feature_names': feature_names,
    'targets': targets,
    'metrics': metrics_summary,
    'crop_stats': crop_stats
}

json_path = os.path.join(ml_dir, 'crop_model_params.json')
with open(json_path, 'w', encoding='utf-8') as f:
    json.dump(json_metadata, f, indent=2)

print(f"Model parameters saved to: {json_path}")
print("\nModel training and joblib file creation completed successfully!")
