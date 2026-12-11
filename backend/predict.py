import sys
import json
import os
import joblib
import pandas as pd
import numpy as np

def run_prediction(crop, quantity_hectares, planted_date_str="2026-09-02", district="Thanjavur"):
    try:
        backend_dir = os.path.dirname(os.path.abspath(__file__))
        joblib_path = os.path.join(backend_dir, 'gb_models.joblib')
        if not os.path.exists(joblib_path):
            joblib_path = os.path.join(backend_dir, 'crop_gradient_boosting_model.joblib')
            
        if not os.path.exists(joblib_path):
            return {"error": f"Model bundle not found at {joblib_path}. Run train_crop_model.py first."}
            
        model_bundle = joblib.load(joblib_path)
        models = model_bundle['models']
        feature_names = model_bundle['feature_names']
        district_intelligence = model_bundle.get('district_intelligence', {})
        
        # Normalize crop and district
        crop_clean = str(crop).strip().title()
        district_clean = str(district).strip().title() if district else 'Thanjavur'
        
        json_path = os.path.join(backend_dir, 'gb_model_params.json')
        if not os.path.exists(json_path):
            json_path = os.path.join(backend_dir, 'crop_model_params.json')
            
        avg_days = 120
        if os.path.exists(json_path):
            with open(json_path, 'r', encoding='utf-8') as f:
                params_meta = json.load(f)
                crop_stats = params_meta.get('crop_stats', {})
                if crop_clean in crop_stats:
                    avg_days = crop_stats[crop_clean]['avg_duration_days']
                if not district_intelligence and 'district_intelligence' in params_meta:
                    district_intelligence = params_meta['district_intelligence']

        # Construct input DataFrame matching trained feature_names
        row_dict = {
            'Planted_Quantity_Hectares': float(quantity_hectares),
            'Duration_Days': float(avg_days)
        }
        
        # Populate Crop and District one-hot encoded flags
        for feature in feature_names:
            if feature.startswith('Crop_'):
                c_name = feature.replace('Crop_', '')
                row_dict[feature] = 1 if c_name.lower() == crop_clean.lower() else 0
            elif feature.startswith('District_'):
                d_name = feature.replace('District_', '')
                row_dict[feature] = 1 if d_name.lower() == district_clean.lower() else 0
                
        input_df = pd.DataFrame([row_dict])
        
        # Ensure exact column presence and order
        for col in feature_names:
            if col not in input_df.columns:
                input_df[col] = 0
        input_df = input_df[feature_names]
        
        predictions = {}
        for target_name, model in models.items():
            pred_val = model.predict(input_df)[0]
            predictions[target_name] = max(0.0, float(round(pred_val, 2)))
            
        # Get district metadata
        dist_info = district_intelligence.get(district_clean, district_intelligence.get('Thanjavur', {
            'nameEn': district_clean,
            'nameTa': district_clean,
            'region': 'Tamil Nadu Agricultural Belt',
            'regionTa': 'தமிழ்நாடு வேளாண் மண்டலம்',
            'soil': 'Alluvial / Loam Soil',
            'soilTa': 'வண்டல் / செம்மண்',
            'advantageEn': 'Regional agricultural cluster with active biomass buyers.',
            'advantageTa': 'பயிர்க்கழிவு வாங்குவோருடன் நேரடி தொடர்பு கொண்ட வேளாண் பகுதி.'
        }))
        
        return {
            "success": True,
            "crop": crop_clean,
            "district": district_clean,
            "district_info": dist_info,
            "quantity_hectares": float(quantity_hectares),
            "predicted_duration_days": avg_days,
            "predictions": predictions
        }
        
    except Exception as e:
        return {"error": str(e)}

if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

    if len(sys.argv) < 3:
        print(json.dumps({"error": "Usage: python predict.py <Crop> <Quantity_Hectares> [Planted_Date] [District]"}))
        sys.exit(1)
        
    crop_arg = sys.argv[1]
    qty_arg = sys.argv[2]
    date_arg = sys.argv[3] if len(sys.argv) > 3 else "2026-09-02"
    district_arg = sys.argv[4] if len(sys.argv) > 4 else "Thanjavur"
    
    res = run_prediction(crop_arg, qty_arg, date_arg, district_arg)
    print(json.dumps(res))
