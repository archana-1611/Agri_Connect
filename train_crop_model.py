import pandas as pd
import numpy as np
import joblib
import json
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import r2_score, mean_absolute_error, root_mean_squared_error

# 1. Load Dataset
DATASET_PATH = 'crop_ai_location_dataset.csv'
if not os.path.exists(DATASET_PATH):
    DATASET_PATH = 'crop_ai_training_dataset.csv'

print(f"Loading dataset from: {DATASET_PATH}")
df = pd.read_csv(DATASET_PATH)

# Ensure District column exists
if 'District' not in df.columns:
    df['District'] = 'Thanjavur'
if 'Soil_Type' not in df.columns:
    df['Soil_Type'] = 'Alluvial Soil'

# 2. Feature Engineering
df['Planted_Date'] = pd.to_datetime(df['Planted_Date'])
df['Expected_Harvest_Date'] = pd.to_datetime(df['Expected_Harvest_Date'])
df['Duration_Days'] = (df['Expected_Harvest_Date'] - df['Planted_Date']).dt.days

# Feature list including District
X_raw = df[['Crop', 'District', 'Planted_Quantity_Hectares', 'Duration_Days']].copy()

# One-hot encode Crop and District
X = pd.get_dummies(X_raw, columns=['Crop', 'District'], drop_first=False)
feature_names = list(X.columns)

targets = [
    'Expected_Yield_Tons',
    'Surplus_Quantity_Tons',
    'Expected_Profit_Main_INR',
    'Expected_Profit_Surplus_INR'
]

models = {}
metrics_summary = {}

print(f"\n--- Training Location-Aware Gradient Boosting Regressors ({len(feature_names)} features) ---")
for target in targets:
    y = df[target]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    gb = GradientBoostingRegressor(
        n_estimators=160,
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

# District agro-climatic and industrial intelligence metadata
DISTRICT_INTELLIGENCE = {
    'Thanjavur': {
        'nameEn': 'Thanjavur',
        'nameTa': 'தஞ்சாவூர்',
        'region': 'Cauvery Delta Region (Rice Bowl)',
        'regionTa': 'காவிரி டெல்டா மண்டலம்',
        'soil': 'Alluvial River Basin Soil',
        'soilTa': 'வண்டல் மண்',
        'topCrops': ['Paddy', 'Banana', 'Sugarcane'],
        'advantageEn': 'High water table and rich river alluvium; produces high-silica paddy straw with strong demand from local dairy farms and oyster mushroom cultivators.',
        'advantageTa': 'செழுமையான வண்டல் மண் மற்றும் பாசன வசதி; பால் பண்ணைகள் மற்றும் காளான் வளர்ப்புக்குத் தேவையான உயர்தர நெல் வைக்கோல் கிடைக்கும்.'
    },
    'Coimbatore': {
        'nameEn': 'Coimbatore',
        'nameTa': 'கோயம்புத்தூர்',
        'region': 'Kongu Western Industrial Corridor',
        'regionTa': 'கொங்கு மண்டலம்',
        'soil': 'Black Cotton & Red Loam',
        'soilTa': 'கரிசல் மற்றும் செம்மண்',
        'topCrops': ['Cotton', 'Coconut', 'Maize', 'Groundnut'],
        'advantageEn': 'Proximity to textile spinning mills, bio-pellet units, and Pollachi coir fiber export clusters for rapid industrial procurement.',
        'advantageTa': 'பருத்தி ஆலைகள், பயோமாஸ் பெல்லட் மற்றும் பொள்ளாச்சி தேங்காய் நார் ஏற்றுமதி மையங்கள் அருகில் உள்ளதால் உடனடி விற்பனை சாத்தியம்.'
    },
    'Erode': {
        'nameEn': 'Erode',
        'nameTa': 'ஈரோடு',
        'region': 'Bhavani River Valley (Sugar & Turmeric Belt)',
        'regionTa': 'பவானி ஆற்றுப் படுகை',
        'soil': 'Clayey Alluvial Loam',
        'soilTa': 'களிமண் கலந்த வண்டல் மண்',
        'topCrops': ['Sugarcane', 'Groundnut', 'Banana', 'Millets'],
        'advantageEn': 'Direct access to paper mills (TNPL) and sugar factory cogeneration boilers that purchase bagasse and trash at premium rates.',
        'advantageTa': 'டி.என்.பி.எல் காகித ஆலை மற்றும் சர்க்கரை ஆலை மின் உற்பத்தி நிலையங்கள் கரும்புச் சக்கையை அதிக விலைக்கு கொள்முதல் செய்கின்றன.'
    },
    'Salem': {
        'nameEn': 'Salem',
        'nameTa': 'சேலம்',
        'region': 'North-Central Agro Zone',
        'regionTa': 'வட மத்திய வேளாண் மண்டலம்',
        'soil': 'Red Sandy Loam',
        'soilTa': 'சிவப்பு மணல் கலந்த வண்டல் மண்',
        'topCrops': ['Millets', 'Groundnut', 'Cotton'],
        'advantageEn': 'Ideal semi-arid climate for millets and groundnuts; groundnut shells are in high demand for boiler fuel briquettes and poultry bedding.',
        'advantageTa': 'சிறுதானியங்கள் மற்றும் நிலக்கடலைக்கு உகந்த பகுதி; கொதிகலன் எரிபொருள் மற்றும் கோழிப் பண்ணைகளுக்கு கடலைத் தோடு அதிக தேவை.'
    },
    'Madurai': {
        'nameEn': 'Madurai',
        'nameTa': 'மதுரை',
        'region': 'Southern Semi-Arid Plains',
        'regionTa': 'தென் சமவெளி மண்டலம்',
        'soil': 'Deep Black Cotton Soil',
        'soilTa': 'ஆழ்ந்த கரிசல் மண்',
        'topCrops': ['Cotton', 'Millets', 'Groundnut'],
        'advantageEn': 'Drought-tolerant crops flourish; cotton stalks and millet stover provide high-carbon input for bio-char production.',
        'advantageTa': 'வறட்சியைத் தாங்கும் பயிர்களுக்கு உகந்தது; பருத்தி குச்சிகள் மற்றும் தானிய தட்டைகள் பயோ-சார் தயாரிக்க உகந்தவை.'
    },
    'Tiruchirappalli': {
        'nameEn': 'Tiruchirappalli',
        'nameTa': 'திருச்சிராப்பள்ளி',
        'region': 'Central Cauvery Basin (Banana Capital)',
        'regionTa': 'மத்திய காவிரி படுகை',
        'soil': 'Fertile Cauvery Alluvial Loam',
        'soilTa': 'காவிரி வண்டல் மண்',
        'topCrops': ['Banana', 'Paddy', 'Sugarcane'],
        'advantageEn': 'World-renowned banana tract; pseudo-stems are procured at premium rates by eco-fiber handicrafts and organic sap fertilizer units.',
        'advantageTa': 'புகழ்பெற்ற வாழை மண்டலம்; வாழைத் தண்டு நார்கள் கைவினைப் பொருட்கள் மற்றும் இயற்கை உரத் திரவ தயாரிப்புக்கு அதிக விலைக்கு விற்கப்படும்.'
    },
    'Dindigul': {
        'nameEn': 'Dindigul',
        'nameTa': 'திண்டுக்கல்',
        'region': 'Western Ghats Foothills Belt',
        'regionTa': 'மேற்கு தொடர்ச்சி மலை அடிவாரம்',
        'soil': 'Red Loamy Soil',
        'soilTa': 'செம்மண்',
        'topCrops': ['Maize', 'Millets', 'Groundnut'],
        'advantageEn': 'High-protein fodder hub; corn stalks and millet stover are processed into summer cattle silage for regional dairies.',
        'advantageTa': 'புரதச்சத்து நிறைந்த தீவன மண்டலம்; சோளத் தட்டைகள் கோடைகால மாட்டுத் தீவன சைலேஜ் தயாரிக்கப் பயன்படுகிறது.'
    },
    'Cuddalore': {
        'nameEn': 'Cuddalore',
        'nameTa': 'கடலூர்',
        'region': 'Coastal Delta Agricultural Belt',
        'regionTa': 'கடற்கரை டெல்டா மண்டலம்',
        'soil': 'Coastal Alluvium & Deep Clay',
        'soilTa': 'கடற்கரை வண்டல் மற்றும் களிமண்',
        'topCrops': ['Sugarcane', 'Paddy', 'Groundnut'],
        'advantageEn': 'Coastal alluvium supports massive cane tonnage; bagasse supplies coastal industrial thermal cogeneration grids.',
        'advantageTa': 'கடற்கரை வண்டல் மண் அதிக கரும்பு மகசூலைத் தருகிறது; கரும்பு சக்கை தொழில் மின் உற்பத்திக்கான முக்கிய ஆதாரமாகும்.'
    },
    'Tirunelveli': {
        'nameEn': 'Tirunelveli',
        'nameTa': 'திருநெல்வேலி',
        'region': 'Tamirabarani Perennial River Basin',
        'regionTa': 'தாமிரபரணி ஆற்றுப் படுகை',
        'soil': 'Deep Alluvial & Red Soil',
        'soilTa': 'ஆழ்ந்த வண்டல் மற்றும் செம்மண்',
        'topCrops': ['Paddy', 'Banana', 'Cotton'],
        'advantageEn': 'Perennial water channels produce consistent double-crop paddy yields with high moisture-retention straw fodder.',
        'advantageTa': 'வற்றாத தாமிரபரணி நதிநீர் பாசனம்; அதிக சத்துள்ள வைக்கோல் மற்றும் வாழைத் தண்டு கழிவுகள் சீராகக் கிடைக்கும்.'
    },
    'Vellore': {
        'nameEn': 'Vellore',
        'nameTa': 'வேலூர்',
        'region': 'Northern Palar Basin',
        'regionTa': 'பாலாறு மண்டலம்',
        'soil': 'Sandy Clay Loam',
        'soilTa': 'மணல் கலந்த களிமண்',
        'topCrops': ['Groundnut', 'Sugarcane', 'Millets'],
        'advantageEn': 'Leading oilseed tract; groundnut shells supply northern boiler clusters and wood-board particle composite plants.',
        'advantageTa': 'முக்கிய எண்ணெய் வித்துப் பகுதி; நிலக்கடலை ஓடுகள் வட மாவட்ட கொதிகலன்கள் மற்றும் துகள் பலகை ஆலைகளுக்கு விற்கப்படுகின்றன.'
    }
}

# 3. Save Model Bundle into both backend/ and ml/
model_bundle = {
    'models': models,
    'feature_names': feature_names,
    'crops': df['Crop'].unique().tolist(),
    'districts': list(DISTRICT_INTELLIGENCE.keys()),
    'metrics': metrics_summary,
    'district_intelligence': DISTRICT_INTELLIGENCE
}

dirs_to_save = [
    os.path.join(os.getcwd(), 'backend'),
    os.path.join(os.getcwd(), 'ml')
]

for d in dirs_to_save:
    os.makedirs(d, exist_ok=True)
    # Save gb_models.joblib
    p1 = os.path.join(d, 'gb_models.joblib')
    joblib.dump(model_bundle, p1)
    print(f"Saved model bundle to: {p1}")
    
    # Save crop_gradient_boosting_model.joblib in ml
    p2 = os.path.join(d, 'crop_gradient_boosting_model.joblib')
    joblib.dump(model_bundle, p2)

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
    'location_aware': True,
    'features_count': len(feature_names),
    'feature_names': feature_names,
    'targets': targets,
    'metrics': metrics_summary,
    'crop_stats': crop_stats,
    'district_intelligence': DISTRICT_INTELLIGENCE
}

for d in dirs_to_save:
    jp = os.path.join(d, 'gb_model_params.json')
    with open(jp, 'w', encoding='utf-8') as f:
        json.dump(json_metadata, f, indent=2, ensure_ascii=False)
    jp2 = os.path.join(d, 'crop_model_params.json')
    with open(jp2, 'w', encoding='utf-8') as f:
        json.dump(json_metadata, f, indent=2, ensure_ascii=False)
    print(f"Saved parameters to: {jp}")

# 5. Quick Verification Inference Test
test_district = 'Thanjavur'
test_crop = 'Paddy'
sample_dict = {
    'Planted_Quantity_Hectares': 4.0,
    'Duration_Days': 120
}
for f in feature_names:
    if f.startswith('Crop_'):
        sample_dict[f] = 1 if f == f'Crop_{test_crop}' else 0
    elif f.startswith('District_'):
        sample_dict[f] = 1 if f == f'District_{test_district}' else 0
    elif f not in sample_dict:
        sample_dict[f] = 0

sample_df = pd.DataFrame([sample_dict])[feature_names]

print(f"\n--- Verification Inference ({test_crop} in {test_district}, 4 Hectares) ---")
for t in targets:
    p_val = models[t].predict(sample_df)[0]
    print(f"Predicted {t}: {p_val:.2f}")

print("\nAll models trained and saved successfully with Indian Location Features!")
