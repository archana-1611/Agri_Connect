import pandas as pd
import numpy as np
import joblib
import json
import os
import random
from datetime import datetime, timedelta
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import r2_score, mean_absolute_error, root_mean_squared_error

# Complete 38 Districts of Tamil Nadu Agro-Intelligence
ALL_TAMILNADU_DISTRICTS = {
    'Thanjavur': {
        'nameEn': 'Thanjavur',
        'nameTa': 'தஞ்சாவூர்',
        'region': 'Cauvery Delta Region (Rice Bowl)',
        'regionTa': 'காவிரி டெல்டா மண்டலம்',
        'soil': 'Alluvial River Basin Soil',
        'soilTa': 'வண்டல் மண்',
        'topCrops': ['Paddy', 'Banana', 'Sugarcane'],
        'yieldMod': { 'Paddy': 1.16, 'Banana': 1.10, 'Sugarcane': 1.05, 'Cotton': 0.94, 'Groundnut': 0.94, 'Millets': 0.90, 'Maize': 0.95, 'Coconut': 1.02 },
        'priceMod': { 'Paddy': 1.08, 'Banana': 1.05, 'Sugarcane': 1.02, 'Cotton': 1.00, 'Groundnut': 1.00, 'Millets': 1.00, 'Maize': 1.00, 'Coconut': 1.00 },
        'advantageEn': 'High water table and rich river alluvium; produces high-silica paddy straw with strong demand from local dairy farms and oyster mushroom cultivators.',
        'advantageTa': 'செழுமையான வண்டல் மண் மற்றும் பாசன வசதி; பால் பண்ணைகள் மற்றும் காளான் வளர்ப்புக்குத் தேவையான உயர்தர நெல் வைக்கோல் கிடைக்கும்.'
    },
    'Tiruvarur': {
        'nameEn': 'Tiruvarur',
        'nameTa': 'திருவாரூர்',
        'region': 'Central Cauvery Delta',
        'regionTa': 'மத்திய காவிரி டெல்டா',
        'soil': 'Heavy Alluvial Clay',
        'soilTa': 'வண்டல் & களிமண்',
        'topCrops': ['Paddy', 'Cotton', 'Sugarcane'],
        'yieldMod': { 'Paddy': 1.18, 'Banana': 1.05, 'Sugarcane': 1.04, 'Cotton': 0.98, 'Groundnut': 0.92, 'Millets': 0.88, 'Maize': 0.92, 'Coconut': 1.00 },
        'priceMod': { 'Paddy': 1.07, 'Banana': 1.03, 'Sugarcane': 1.02, 'Cotton': 1.02, 'Groundnut': 1.00, 'Millets': 0.98, 'Maize': 1.00, 'Coconut': 1.00 },
        'advantageEn': 'Delta heartland with rich river silts; surplus paddy straw supplies industrial cardboard manufacturing and cattle silage baling units.',
        'advantageTa': 'காவிரி வண்டல் மண் வளம்; நெல் வைக்கோல் அட்டைப் பெட்டி தயாரிப்பு ஆலைகளுக்கும் மாட்டுத் தீவன பேலிங் நிலையங்களுக்கும் அதிகம் விற்கப்படுகிறது.'
    },
    'Nagapattinam': {
        'nameEn': 'Nagapattinam',
        'nameTa': 'நாகப்பட்டினம்',
        'region': 'Coastal Cauvery Delta',
        'regionTa': 'கடலோர காவிரி டெல்டா',
        'soil': 'Coastal Alluvium & Saline Loam',
        'soilTa': 'கடலோர வண்டல் மண்',
        'topCrops': ['Paddy', 'Groundnut', 'Coconut'],
        'yieldMod': { 'Paddy': 1.08, 'Coconut': 1.12, 'Groundnut': 1.04, 'Banana': 0.98, 'Sugarcane': 0.96, 'Cotton': 0.92, 'Millets': 0.90, 'Maize': 0.92 },
        'priceMod': { 'Paddy': 1.04, 'Coconut': 1.08, 'Groundnut': 1.02, 'Banana': 1.00, 'Sugarcane': 0.98, 'Cotton': 0.98, 'Millets': 0.98, 'Maize': 1.00 },
        'advantageEn': 'Coastal delta strip; coconut coir husks and saline-resistant paddy straw support coastal bio-mulching and erosion barrier production.',
        'advantageTa': 'கடற்கரை டெல்டா பகுதி; தேங்காய் மட்டை நார் மற்றும் வைக்கோல் கடலோர மண் அரிப்பு தடுப்பு மற்றும் மூடாக்கு தயாரிப்புக்கு பயன்படுகிறது.'
    },
    'Mayiladuthurai': {
        'nameEn': 'Mayiladuthurai',
        'nameTa': 'மயிலாடுதுறை',
        'region': 'Lower Cauvery River Valley',
        'regionTa': 'கீழ் காவிரி படுகை',
        'soil': 'Fertile Alluvial Silt',
        'soilTa': 'செழுமையான வண்டல் மண்',
        'topCrops': ['Paddy', 'Banana', 'Sugarcane'],
        'yieldMod': { 'Paddy': 1.17, 'Banana': 1.12, 'Sugarcane': 1.06, 'Cotton': 0.95, 'Groundnut': 0.95, 'Millets': 0.90, 'Maize': 0.94, 'Coconut': 1.04 },
        'priceMod': { 'Paddy': 1.08, 'Banana': 1.06, 'Sugarcane': 1.03, 'Cotton': 1.00, 'Groundnut': 1.00, 'Millets': 0.98, 'Maize': 1.00, 'Coconut': 1.02 },
        'advantageEn': 'Cauvery tail-end alluvial belt; abundant banana pseudo-stem and paddy residue supply regional eco-fiber and vermicompost processors.',
        'advantageTa': 'காவிரி கடைமடை செழுமை; வாழைத் தண்டு நார் கைவினைஞர்களுக்கும் மண்புழு உரம் தயாரிப்பாளர்களுக்கும் அதிக வருவாய் தருகிறது.'
    },
    'Cuddalore': {
        'nameEn': 'Cuddalore',
        'nameTa': 'கடலூர்',
        'region': 'Coastal Delta Agro Belt',
        'regionTa': 'கடற்கரை டெல்டா மண்டலம்',
        'soil': 'Coastal Alluvium & Deep Clay',
        'soilTa': 'கடற்கரை வண்டல் & களிமண்',
        'topCrops': ['Sugarcane', 'Paddy', 'Groundnut'],
        'yieldMod': { 'Sugarcane': 1.15, 'Paddy': 1.08, 'Groundnut': 1.05, 'Banana': 1.00, 'Cotton': 0.96, 'Millets': 0.92, 'Maize': 0.98, 'Coconut': 1.06 },
        'priceMod': { 'Sugarcane': 1.14, 'Paddy': 1.04, 'Groundnut': 1.02, 'Banana': 1.00, 'Cotton': 0.98, 'Millets': 0.96, 'Maize': 1.00, 'Coconut': 1.04 },
        'advantageEn': 'Major cane processing zone; bagasse directly feeds coastal industrial thermal cogeneration boilers.',
        'advantageTa': 'முக்கிய கரும்பு மண்டலம்; சர்க்கரை ஆலை கரும்புச் சக்கை கடலோர தொழில் மின் உற்பத்தி நிலையங்களுக்கு அதிக விலைக்கு விற்கப்படுகிறது.'
    },
    'Viluppuram': {
        'nameEn': 'Viluppuram',
        'nameTa': 'விழுப்புரம்',
        'region': 'Northern Coastal Plains',
        'regionTa': 'வட கடலோர சமவெளி',
        'soil': 'Red Sandy Loam & Alluvium',
        'soilTa': 'செம்மண் & வண்டல் மண்',
        'topCrops': ['Sugarcane', 'Groundnut', 'Paddy'],
        'yieldMod': { 'Sugarcane': 1.14, 'Groundnut': 1.12, 'Paddy': 1.04, 'Banana': 0.98, 'Cotton': 0.98, 'Millets': 1.02, 'Maize': 1.00, 'Coconut': 1.00 },
        'priceMod': { 'Sugarcane': 1.10, 'Groundnut': 1.06, 'Paddy': 1.02, 'Banana': 0.98, 'Cotton': 1.00, 'Millets': 1.02, 'Maize': 1.00, 'Coconut': 1.00 },
        'advantageEn': 'High-yield groundnut and sugarcane belt; groundnut pods and cane bagasse supply biomass briquetting plants and dairy cooperatives.',
        'advantageTa': 'நிலக்கடலை மற்றும் கரும்பு செழிப்பு; கடலைத் தோடு பயோமாஸ் பிரிக்கெட் தயாரிப்பாளர்களுக்கும் கரும்புத் தோகை கால்நடைகளுக்கும் பயன்படுகிறது.'
    },
    'Kallakurichi': {
        'nameEn': 'Kallakurichi',
        'nameTa': 'கள்ளக்குறிச்சி',
        'region': 'Gomukhi Basin Foothills',
        'regionTa': 'கோமுகி நதி படுகை',
        'soil': 'Clayey Loam & Red Soil',
        'soilTa': 'களிமண் வண்டல் & செம்மண்',
        'topCrops': ['Sugarcane', 'Maize', 'Paddy'],
        'yieldMod': { 'Sugarcane': 1.16, 'Maize': 1.10, 'Paddy': 1.06, 'Groundnut': 1.05, 'Cotton': 1.00, 'Millets': 1.02, 'Banana': 0.96, 'Coconut': 0.98 },
        'priceMod': { 'Sugarcane': 1.12, 'Maize': 1.06, 'Paddy': 1.02, 'Groundnut': 1.04, 'Cotton': 1.00, 'Millets': 1.00, 'Banana': 0.96, 'Coconut': 0.98 },
        'advantageEn': 'Rich river basin fed by Gomukhi and Manimuktha rivers; massive cane trash and maize stalks feed modern biomass pellet factories.',
        'advantageTa': 'கோமுகி மற்றும் மணிமுத்தாறு நதிப் படுகை; சோளத் தட்டை மற்றும் கரும்புத் தோகை நவீன பயோ-பெல்லட் ஆலைகளுக்கு விற்பனையாகிறது.'
    },
    'Tiruchirappalli': {
        'nameEn': 'Tiruchirappalli',
        'nameTa': 'திருச்சிராப்பள்ளி',
        'region': 'Central Cauvery Basin (Banana Capital)',
        'regionTa': 'மத்திய காவிரி படுகை',
        'soil': 'Cauvery Alluvial Loam',
        'soilTa': 'காவிரி வண்டல் மண்',
        'topCrops': ['Banana', 'Paddy', 'Sugarcane'],
        'yieldMod': { 'Banana': 1.22, 'Paddy': 1.11, 'Sugarcane': 1.08, 'Cotton': 0.96, 'Groundnut': 0.98, 'Millets': 0.94, 'Maize': 1.00, 'Coconut': 1.04 },
        'priceMod': { 'Banana': 1.20, 'Paddy': 1.06, 'Sugarcane': 1.08, 'Cotton': 1.00, 'Groundnut': 1.00, 'Millets': 0.98, 'Maize': 1.00, 'Coconut': 1.02 },
        'advantageEn': 'World-renowned banana hub; pseudo-stems are procured at premium rates by eco-fiber handicrafts and organic sap fertilizer units.',
        'advantageTa': 'வாழை சாகுபடியின் தலைநகரம்; வாழைத் தண்டு நாரெடுத்து கைவினைப் பொருட்களுக்கும், சாறு இயற்கை திரவ உரத்துக்கும் அதிக விலைக்கு விற்கப்படும்.'
    },
    'Perambalur': {
        'nameEn': 'Perambalur',
        'nameTa': 'பெரம்பலூர்',
        'region': 'Central Rainfed Agro Zone (Maize Capital)',
        'regionTa': 'மத்திய மானாவாரி மண்டலம்',
        'soil': 'Deep Black Soil',
        'soilTa': 'ஆழ்ந்த கரிசல் மண்',
        'topCrops': ['Maize', 'Cotton', 'Millets'],
        'yieldMod': { 'Maize': 1.24, 'Cotton': 1.14, 'Millets': 1.12, 'Groundnut': 1.04, 'Sugarcane': 0.92, 'Paddy': 0.90, 'Banana': 0.88, 'Coconut': 0.92 },
        'priceMod': { 'Maize': 1.15, 'Cotton': 1.10, 'Millets': 1.08, 'Groundnut': 1.02, 'Sugarcane': 0.96, 'Paddy': 0.96, 'Banana': 0.92, 'Coconut': 0.94 },
        'advantageEn': 'Tamil Nadu largest corn granary; corn stalks and cobs supply animal feed silage manufacturers and industrial starches.',
        'advantageTa:': 'தமிழகத்தின் சோளக் களஞ்சியம்; சோளத் தட்டைகள் கால்நடை சைலேஜ் தீவன நிறுவனங்களுக்கும், சக்கை ஸ்டார்ச் ஆலைகளுக்கும் அதிக தேவை.',
        'advantageTa': 'தமிழகத்தின் சோளக் களஞ்சியம்; சோளத் தட்டைகள் கால்நடை சைலேஜ் தீவன நிறுவனங்களுக்கும், சக்கை ஸ்டார்ச் ஆலைகளுக்கும் அதிக தேவை.'
    },
    'Ariyalur': {
        'nameEn': 'Ariyalur',
        'nameTa': 'அரியலூர்',
        'region': 'Marudhaiyar River Basin',
        'regionTa': 'மருதையாறு மண்டலம்',
        'soil': 'Calcareous Black & Red Soil',
        'soilTa': 'சுண்ணாம்பு கலந்த கரிசல் & செம்மண்',
        'topCrops': ['Maize', 'Sugarcane', 'Cotton'],
        'yieldMod': { 'Maize': 1.15, 'Sugarcane': 1.08, 'Cotton': 1.08, 'Groundnut': 1.04, 'Paddy': 0.96, 'Millets': 1.06, 'Banana': 0.92, 'Coconut': 0.95 },
        'priceMod': { 'Maize': 1.08, 'Sugarcane': 1.04, 'Cotton': 1.06, 'Groundnut': 1.02, 'Paddy': 0.98, 'Millets': 1.04, 'Banana': 0.95, 'Coconut': 0.96 },
        'advantageEn': 'High calcium black soil tracts; crop biomass residues supply local cement plant kiln alternative fuels.',
        'advantageTa': 'சுண்ணாம்பு சத்து நிறைந்த மண்; சோளம் மற்றும் பருத்தி கழிவுகள் சிமெண்ட் ஆலை கொதிகலன் எரிபொருளாக பயன்படுத்தப்படுகின்றன.'
    },
    'Karur': {
        'nameEn': 'Karur',
        'nameTa': 'கரூர்',
        'region': 'Amaravathi Basin',
        'regionTa': 'அமராவதி ஆற்றுப் படுகை',
        'soil': 'Sandy Loam & Alluvium',
        'soilTa': 'மணல் கலந்த வண்டல் மண்',
        'topCrops': ['Banana', 'Sugarcane', 'Millets'],
        'yieldMod': { 'Banana': 1.15, 'Sugarcane': 1.12, 'Millets': 1.04, 'Paddy': 1.02, 'Maize': 1.04, 'Cotton': 1.02, 'Groundnut': 1.02, 'Coconut': 1.02 },
        'priceMod': { 'Banana': 1.10, 'Sugarcane': 1.12, 'Millets': 1.04, 'Paddy': 1.02, 'Maize': 1.02, 'Cotton': 1.04, 'Groundnut': 1.02, 'Coconut': 1.02 },
        'advantageEn': 'Proximity to TNPL Kagithapuram paper mill; premium purchase of bagasse and agricultural residues for paper pulp.',
        'advantageTa': 'டி.என்.பி.எல் காகித ஆலை அருகே உள்ளதால் கரும்புச் சக்கை மற்றும் வேளாண் கழிவுகள் உடனடி அதிக விலைக்கு கொள்முதல் செய்யப்படுகின்றன.'
    },
    'Pudukkottai': {
        'nameEn': 'Pudukkottai',
        'nameTa': 'புதுக்கோட்டை',
        'region': 'Southern Delta Fringe',
        'regionTa': 'தென் டெல்டா விளிம்பு',
        'soil': 'Laterite & Red Sandy Loam',
        'soilTa': 'செம்மண் & சரளை மண்',
        'topCrops': ['Groundnut', 'Paddy', 'Millets'],
        'yieldMod': { 'Groundnut': 1.14, 'Millets': 1.10, 'Paddy': 1.02, 'Maize': 1.04, 'Coconut': 1.04, 'Cotton': 0.98, 'Sugarcane': 0.95, 'Banana': 0.94 },
        'priceMod': { 'Groundnut': 1.08, 'Millets': 1.06, 'Paddy': 1.02, 'Maize': 1.02, 'Coconut': 1.02, 'Cotton': 1.00, 'Sugarcane': 0.98, 'Banana': 0.96 },
        'advantageEn': 'Well-drained red laterite tracts; groundnut hulls supply northern briquetting units and local organic bio-fertilizer plants.',
        'advantageTa': 'வடிகால் வசதி கொண்ட செம்மண்; கடலை ஓடுகள் பிரிக்கெட் ஆலைகளுக்கும் இயற்கை உர தயாரிப்புக்கும் பயன்படுகின்றன.'
    },
    'Salem': {
        'nameEn': 'Salem',
        'nameTa': 'சேலம்',
        'region': 'North-Central Agro Zone',
        'regionTa': 'வட மத்திய வேளாண் மண்டலம்',
        'soil': 'Red Sandy Loam',
        'soilTa': 'சிவப்பு மணல் கலந்த வண்டல் மண்',
        'topCrops': ['Millets', 'Groundnut', 'Cotton'],
        'yieldMod': { 'Millets': 1.16, 'Groundnut': 1.10, 'Maize': 1.08, 'Cotton': 1.04, 'Sugarcane': 0.96, 'Paddy': 0.92, 'Banana': 0.92, 'Coconut': 0.96 },
        'priceMod': { 'Millets': 1.12, 'Groundnut': 1.06, 'Maize': 1.05, 'Cotton': 1.02, 'Sugarcane': 0.98, 'Paddy': 0.98, 'Banana': 0.95, 'Coconut': 0.98 },
        'advantageEn': 'Semi-arid climate ideal for millets and groundnuts; groundnut shells are in high demand for boiler fuel briquettes and poultry bedding.',
        'advantageTa': 'சிறுதானியங்கள் மற்றும் நிலக்கடலைக்கு உகந்த பகுதி; கொதிகலன் எரிபொருள் மற்றும் கோழிப் பண்ணைகளுக்கு கடலைத் தோடு அதிக தேவை.'
    },
    'Namakkal': {
        'nameEn': 'Namakkal',
        'nameTa': 'நாமக்கல்',
        'region': 'Central Poultry & Tapioca Belt (Egg City)',
        'regionTa': 'நாமக்கல் வேளாண் & பண்ணை மண்டலம்',
        'soil': 'Red Loam & Gravelly Soil',
        'soilTa': 'செம்மண் மற்றும் சரளை',
        'topCrops': ['Maize', 'Millets', 'Groundnut'],
        'yieldMod': { 'Maize': 1.18, 'Millets': 1.14, 'Groundnut': 1.08, 'Cotton': 1.02, 'Sugarcane': 0.96, 'Paddy': 0.92, 'Banana': 0.94, 'Coconut': 0.98 },
        'priceMod': { 'Maize': 1.14, 'Millets': 1.10, 'Groundnut': 1.06, 'Cotton': 1.02, 'Sugarcane': 0.98, 'Paddy': 0.98, 'Banana': 0.96, 'Coconut': 1.00 },
        'advantageEn': 'Poultry capital of South India; immense daily demand for maize stalks, straw bedding, and groundnut hulls for commercial poultry farms.',
        'advantageTa': 'தென்னிந்தியாவின் முட்டை நகரம்; கோழிப் பண்ணைகளுக்குத் தேவையான படுக்கைப் பொருட்கள் மற்றும் மாட்டுத் தீவனத்திற்கு எப்போதும் அதிக தேவை.'
    },
    'Dharmapuri': {
        'nameEn': 'Dharmapuri',
        'nameTa': 'தருமபுரி',
        'region': 'North-Western Dry Agro Zone',
        'regionTa': 'வடமேற்கு வறண்ட மண்டலம்',
        'soil': 'Red Sandy Loam',
        'soilTa': 'சிவப்பு மணல் மண்',
        'topCrops': ['Millets', 'Groundnut', 'Maize'],
        'yieldMod': { 'Millets': 1.20, 'Groundnut': 1.10, 'Maize': 1.12, 'Cotton': 1.02, 'Sugarcane': 0.94, 'Paddy': 0.90, 'Banana': 0.90, 'Coconut': 0.94 },
        'priceMod': { 'Millets': 1.14, 'Groundnut': 1.06, 'Maize': 1.06, 'Cotton': 1.02, 'Sugarcane': 0.96, 'Paddy': 0.96, 'Banana': 0.94, 'Coconut': 0.96 },
        'advantageEn': 'Top millet producer in Tamil Nadu (Ragi & Samai); millet straw and husk are premium nutritious fodder for sheep and livestock rearing.',
        'advantageTa': 'ராகி மற்றும் சிறுதானியங்களின் முக்கிய உற்பத்தி மையம்; தானிய தட்டை கால்நடைகளுக்கு அதிக சத்துள்ள உலர் தீவனமாக விற்கப்படுகிறது.'
    },
    'Krishnagiri': {
        'nameEn': 'Krishnagiri',
        'nameTa': 'கிருஷ்ணகிரி',
        'region': 'High-Elevation Plateau Zone',
        'regionTa': 'பீடபூமி மண்டலம்',
        'soil': 'Red Gravelly Loam',
        'soilTa': 'சரளை கலந்த செம்மண்',
        'topCrops': ['Millets', 'Maize', 'Groundnut'],
        'yieldMod': { 'Millets': 1.18, 'Maize': 1.12, 'Groundnut': 1.08, 'Cotton': 1.00, 'Sugarcane': 0.94, 'Paddy': 0.92, 'Banana': 0.92, 'Coconut': 0.96 },
        'priceMod': { 'Millets': 1.12, 'Maize': 1.06, 'Groundnut': 1.04, 'Cotton': 1.00, 'Sugarcane': 0.96, 'Paddy': 0.96, 'Banana': 0.94, 'Coconut': 0.96 },
        'advantageEn': 'Border proximity to Bengaluru agro-processing hubs; organic crop biomass residues supply high-value urban vermicomposters.',
        'advantageTa': 'பெங்களூரு சந்தைக்கு அருகாமை; பயிர் கழிவுகள் நகர்ப்புற இயற்கை உரம் தயாரிப்பு ஆலைகளுக்கு நல்ல விலைக்கு விற்கப்படுகின்றன.'
    },
    'Erode': {
        'nameEn': 'Erode',
        'nameTa': 'ஈரோடு',
        'region': 'Bhavani River Valley (Sugar & Turmeric Belt)',
        'regionTa': 'பவானி ஆற்றுப் படுகை',
        'soil': 'Clayey Alluvial Loam',
        'soilTa': 'களிமண் கலந்த வண்டல் மண்',
        'topCrops': ['Sugarcane', 'Banana', 'Groundnut', 'Millets'],
        'yieldMod': { 'Sugarcane': 1.18, 'Groundnut': 1.06, 'Banana': 1.08, 'Cotton': 1.02, 'Paddy': 1.00, 'Millets': 0.98, 'Maize': 1.04, 'Coconut': 1.05 },
        'priceMod': { 'Sugarcane': 1.22, 'Groundnut': 1.04, 'Banana': 1.05, 'Cotton': 1.02, 'Paddy': 1.00, 'Millets': 1.02, 'Maize': 1.04, 'Coconut': 1.05 },
        'advantageEn': 'Direct access to paper mills and sugar cogeneration boilers that purchase bagasse and trash at premium rates.',
        'advantageTa': 'காகித ஆலை மற்றும் சர்க்கரை ஆலை மின் உற்பத்தி நிலையங்கள் கரும்புச் சக்கையை அதிக விலைக்கு கொள்முதல் செய்கின்றன.'
    },
    'Tiruppur': {
        'nameEn': 'Tiruppur',
        'nameTa': 'திருப்பூர்',
        'region': 'Kongu Western Semi-Arid Belt',
        'regionTa': 'கொங்கு ஆடை உற்பத்தி & கரிசல் மண்டலம்',
        'soil': 'Deep Black Cotton Soil',
        'soilTa': 'ஆழ்ந்த கரிசல் மண்',
        'topCrops': ['Cotton', 'Maize', 'Coconut'],
        'yieldMod': { 'Cotton': 1.18, 'Maize': 1.12, 'Coconut': 1.10, 'Groundnut': 1.06, 'Millets': 1.06, 'Sugarcane': 0.96, 'Paddy': 0.92, 'Banana': 0.94 },
        'priceMod': { 'Cotton': 1.16, 'Maize': 1.08, 'Coconut': 1.08, 'Groundnut': 1.04, 'Millets': 1.04, 'Sugarcane': 0.98, 'Paddy': 0.98, 'Banana': 0.96 },
        'advantageEn': 'Textile export hub; cotton stalks and ginning residues supply particle board manufacturers and bio-fuel pellet units.',
        'advantageTa': 'பனியன் மற்றும் ஜவுளி தலைநகரம்; பருத்தி தட்டுகள் துகள் பலகை (Particle board) மற்றும் பயோ-எரிபொருள் ஆலைகளுக்கு விற்கப்படுகின்றன.'
    },
    'Coimbatore': {
        'nameEn': 'Coimbatore',
        'nameTa': 'கோயம்புத்தூர்',
        'region': 'Kongu Industrial & Agro Corridor',
        'regionTa': 'கொங்கு மண்டலம்',
        'soil': 'Black Cotton & Red Loam',
        'soilTa': 'கரிசல் மற்றும் செம்மண்',
        'topCrops': ['Cotton', 'Coconut', 'Maize', 'Groundnut'],
        'yieldMod': { 'Cotton': 1.15, 'Coconut': 1.16, 'Maize': 1.10, 'Groundnut': 1.08, 'Millets': 1.06, 'Banana': 1.00, 'Sugarcane': 0.98, 'Paddy': 0.95 },
        'priceMod': { 'Cotton': 1.12, 'Coconut': 1.12, 'Maize': 1.06, 'Groundnut': 1.05, 'Millets': 1.08, 'Banana': 1.02, 'Sugarcane': 1.05, 'Paddy': 1.02 },
        'advantageEn': 'Proximity to textile spinning mills, bio-pellet units, and Pollachi coir fiber export clusters for rapid industrial procurement.',
        'advantageTa': 'பருத்தி ஆலைகள், பயோமாஸ் பெல்லட் மற்றும் பொள்ளாச்சி தேங்காய் நார் ஏற்றுமதி மையங்கள் அருகில் உள்ளதால் உடனடி விற்பனை சாத்தியம்.'
    },
    'Nilgiris': {
        'nameEn': 'Nilgiris',
        'nameTa': 'நீலகிரி',
        'region': 'Western Ghats High Altitude Zone',
        'regionTa': 'மலை வேளாண் மண்டலம்',
        'soil': 'Laterite Mountain Soil',
        'soilTa': 'மலை சரளை மண்',
        'topCrops': ['Millets', 'Banana', 'Maize'],
        'yieldMod': { 'Millets': 1.10, 'Maize': 1.04, 'Banana': 1.00, 'Groundnut': 0.88, 'Cotton': 0.82, 'Sugarcane': 0.80, 'Paddy': 0.85, 'Coconut': 0.80 },
        'priceMod': { 'Millets': 1.12, 'Maize': 1.06, 'Banana': 1.05, 'Groundnut': 1.00, 'Cotton': 0.95, 'Sugarcane': 0.90, 'Paddy': 1.00, 'Coconut': 0.95 },
        'advantageEn': 'High organic carbon mountain soil; agricultural biomass is essential for hillside soil erosion control terracing and cold-climate compost.',
        'advantageTa': 'இயற்கை கரிமச்சத்து மிக்க மலை மண்; பயிர் கழிவுகள் மலைச்சரிவு மண் அரிப்பு தடுப்பு மற்றும் இயற்கை உரம் தயாரிக்க மிகவும் பயன்படுகின்றன.'
    },
    'Dindigul': {
        'nameEn': 'Dindigul',
        'nameTa': 'திண்டுக்கல்',
        'region': 'Western Ghats Foothills Belt',
        'regionTa': 'மேற்கு தொடர்ச்சி மலை அடிவாரம்',
        'soil': 'Red Loamy Soil',
        'soilTa': 'செம்மண்',
        'topCrops': ['Maize', 'Millets', 'Groundnut'],
        'yieldMod': { 'Maize': 1.16, 'Millets': 1.12, 'Groundnut': 1.08, 'Cotton': 1.04, 'Banana': 1.02, 'Paddy': 0.94, 'Sugarcane': 0.94, 'Coconut': 1.00 },
        'priceMod': { 'Maize': 1.08, 'Millets': 1.08, 'Groundnut': 1.05, 'Cotton': 1.02, 'Banana': 1.02, 'Paddy': 0.98, 'Sugarcane': 0.96, 'Coconut': 1.00 },
        'advantageEn': 'High-protein fodder hub; corn stalks and millet stover are processed into summer cattle silage for regional dairies.',
        'advantageTa': 'புரதச்சத்து நிறைந்த தீவன மண்டலம்; சோளத் தட்டைகள் கோடைகால மாட்டுத் தீவன சைலேஜ் தயாரிக்கப் பயன்படுகிறது.'
    },
    'Theni': {
        'nameEn': 'Theni',
        'nameTa': 'தேனி',
        'region': 'Cumbum Valley Agro Corridor',
        'regionTa': 'கம்பம் பள்ளத்தாக்கு மண்டலம்',
        'soil': 'Rich Alluvium & Forest Loam',
        'soilTa': 'செழுமையான வண்டல் & காடுகளின் வளமான மண்',
        'topCrops': ['Banana', 'Sugarcane', 'Cotton'],
        'yieldMod': { 'Banana': 1.25, 'Sugarcane': 1.14, 'Cotton': 1.10, 'Paddy': 1.08, 'Coconut': 1.08, 'Maize': 1.06, 'Groundnut': 1.02, 'Millets': 0.98 },
        'priceMod': { 'Banana': 1.18, 'Sugarcane': 1.10, 'Cotton': 1.08, 'Paddy': 1.04, 'Coconut': 1.06, 'Maize': 1.02, 'Groundnut': 1.02, 'Millets': 1.00 },
        'advantageEn': 'Fertile perennial Cumbum valley; top-tier banana stem fiber extraction clusters and organic export-grade compost hubs.',
        'advantageTa': 'வற்றாத கம்பம் பள்ளத்தாக்கு வளம்; உயர்தர வாழை நார் தயாரிப்பு ஆலைகளும் ஏற்றுமதி இயற்கை உர ஆலைகளும் கழிவுகளை உடனே வாங்குகின்றன.'
    },
    'Madurai': {
        'nameEn': 'Madurai',
        'nameTa': 'மதுரை',
        'region': 'Southern Semi-Arid Plains (Vaigai Basin)',
        'regionTa': 'தென் சமவெளி மண்டலம் (வைகை படுகை)',
        'soil': 'Deep Black Cotton Soil',
        'soilTa': 'ஆழ்ந்த கரிசல் மண்',
        'topCrops': ['Cotton', 'Millets', 'Paddy'],
        'yieldMod': { 'Cotton': 1.14, 'Millets': 1.10, 'Groundnut': 1.04, 'Paddy': 1.02, 'Sugarcane': 0.96, 'Banana': 0.96, 'Maize': 1.05, 'Coconut': 0.98 },
        'priceMod': { 'Cotton': 1.10, 'Millets': 1.06, 'Groundnut': 1.02, 'Paddy': 1.02, 'Sugarcane': 0.98, 'Banana': 0.98, 'Maize': 1.02, 'Coconut': 1.00 },
        'advantageEn': 'Drought-tolerant crops flourish; cotton stalks and millet stover provide high-carbon input for bio-char and soil enrichment.',
        'advantageTa': 'வறட்சியைத் தாங்கும் பயிர்களுக்கு உகந்தது; பருத்தி குச்சிகள் மற்றும் தானிய தட்டைகள் பயோ-சார் தயாரிக்க உகந்தவை.'
    },
    'Sivaganga': {
        'nameEn': 'Sivaganga',
        'nameTa': 'சிவகங்கை',
        'region': 'Southern Tank Irrigated Plains',
        'regionTa': 'தென் கண்மாய் பாசன சமவெளி',
        'soil': 'Red Sandy Loam',
        'soilTa': 'செம்மண் மற்றும் மணல்',
        'topCrops': ['Paddy', 'Groundnut', 'Millets'],
        'yieldMod': { 'Paddy': 1.04, 'Groundnut': 1.08, 'Millets': 1.12, 'Cotton': 1.02, 'Maize': 1.02, 'Sugarcane': 0.92, 'Banana': 0.92, 'Coconut': 0.96 },
        'priceMod': { 'Paddy': 1.02, 'Groundnut': 1.04, 'Millets': 1.06, 'Cotton': 1.02, 'Maize': 1.02, 'Sugarcane': 0.96, 'Banana': 0.94, 'Coconut': 0.98 },
        'advantageEn': 'Rainfed agricultural zone; paddy straw and millet husk are critical dry-season fodder for local animal husbandry networks.',
        'advantageTa': 'மானாவாரி வேளாண் மண்டலம்; நெல் வைக்கோல் மற்றும் தட்டை கோடைகால கால்நடை வளர்ப்புக்கு இன்றியமையாத உணவாக விற்கப்படுகிறது.'
    },
    'Virudhunagar': {
        'nameEn': 'Virudhunagar',
        'nameTa': 'விருதுநகர்',
        'region': 'Southern Cotton & Oilseed Tract',
        'regionTa': 'தென் பருத்தி & எண்ணெய் வித்து மண்டலம்',
        'soil': 'Deep Black Cotton Soil',
        'soilTa': 'கரிசல் மண்',
        'topCrops': ['Cotton', 'Millets', 'Groundnut'],
        'yieldMod': { 'Cotton': 1.16, 'Millets': 1.12, 'Groundnut': 1.08, 'Maize': 1.06, 'Paddy': 0.92, 'Sugarcane': 0.92, 'Banana': 0.90, 'Coconut': 0.96 },
        'priceMod': { 'Cotton': 1.14, 'Millets': 1.08, 'Groundnut': 1.06, 'Maize': 1.04, 'Paddy': 0.98, 'Sugarcane': 0.96, 'Banana': 0.92, 'Coconut': 0.98 },
        'advantageEn': 'Major cotton trading market; cotton plant residues and oilseed cake husks supply industrial fuel briquettes and cattle feed mills.',
        'advantageTa': 'பருத்தி மற்றும் எண்ணெய் வித்து வர்த்தக மையம்; பருத்தி குச்சிகள் தொழில் கொதிகலன் எரிபொருளாகவும் தவிடு தீவனமாகவும் விற்கப்படும்.'
    },
    'Ramanathapuram': {
        'nameEn': 'Ramanathapuram',
        'nameTa': 'இராமநாதபுரம்',
        'region': 'Coastal Saline Dry Zone',
        'regionTa': 'கடலோர வறண்ட மண்டலம்',
        'soil': 'Coastal Sandy & Saline Soil',
        'soilTa': 'கடலோர மணல் & உவர் மண்',
        'topCrops': ['Millets', 'Cotton', 'Paddy'],
        'yieldMod': { 'Millets': 1.14, 'Cotton': 1.08, 'Paddy': 0.98, 'Groundnut': 0.98, 'Coconut': 1.02, 'Maize': 0.98, 'Sugarcane': 0.88, 'Banana': 0.88 },
        'priceMod': { 'Millets': 1.08, 'Cotton': 1.06, 'Paddy': 1.02, 'Groundnut': 1.00, 'Coconut': 1.02, 'Maize': 1.00, 'Sugarcane': 0.92, 'Banana': 0.92 },
        'advantageEn': 'Arid coastal belt; high-lignin cotton stalks and salt-hardy straw provide excellent inputs for bio-char carbon sequestration.',
        'advantageTa': 'வறண்ட கடலோர மண்டலம்; பருத்தி குச்சிகள் மற்றும் கடின வைக்கோல் பயோ-சார் நில கரிம மீட்புக்கு அதிகம் பயன்படுகின்றன.'
    },
    'Thoothukudi': {
        'nameEn': 'Thoothukudi',
        'nameTa': 'தூத்துக்குடி',
        'region': 'Lower Tamirabarani & Coastal Plains',
        'regionTa': 'கீழ் தாமிரபரணி & கடலோர மண்டலம்',
        'soil': 'Black Cotton & Coastal Alluvium',
        'soilTa': 'கரிசல் & உவர் மண்',
        'topCrops': ['Cotton', 'Millets', 'Banana'],
        'yieldMod': { 'Cotton': 1.15, 'Banana': 1.12, 'Millets': 1.10, 'Paddy': 1.04, 'Maize': 1.04, 'Groundnut': 1.00, 'Sugarcane': 0.94, 'Coconut': 1.04 },
        'priceMod': { 'Cotton': 1.12, 'Banana': 1.08, 'Millets': 1.06, 'Paddy': 1.02, 'Maize': 1.02, 'Groundnut': 1.00, 'Sugarcane': 0.96, 'Coconut': 1.04 },
        'advantageEn': 'Port logistics proximity; surplus crop residues, banana pseudo-stems, and coir pith are exported through international maritime terminals.',
        'advantageTa': 'துறைமுக ஏற்றுமதி வாய்ப்பு; வாழை நார்ப்பொருட்கள் மற்றும் தேங்காய் நார் கழிவுகள் கடல்வழியாக வெளிநாடுகளுக்கு ஏற்றுமதியாகின்றன.'
    },
    'Tirunelveli': {
        'nameEn': 'Tirunelveli',
        'nameTa': 'திருநெல்வேலி',
        'region': 'Tamirabarani Perennial River Basin',
        'regionTa': 'தாமிரபரணி ஆற்றுப் படுகை',
        'soil': 'Deep Alluvial & Red Soil',
        'soilTa': 'ஆழ்ந்த வண்டல் மற்றும் செம்மண்',
        'topCrops': ['Paddy', 'Banana', 'Cotton'],
        'yieldMod': { 'Paddy': 1.14, 'Banana': 1.12, 'Cotton': 1.06, 'Groundnut': 1.00, 'Sugarcane': 0.98, 'Millets': 0.96, 'Maize': 1.00, 'Coconut': 1.08 },
        'priceMod': { 'Paddy': 1.08, 'Banana': 1.08, 'Cotton': 1.04, 'Groundnut': 1.00, 'Sugarcane': 0.98, 'Millets': 0.98, 'Maize': 1.00, 'Coconut': 1.06 },
        'advantageEn': 'Perennial water channels produce consistent double-crop paddy yields with high moisture-retention straw fodder.',
        'advantageTa': 'வற்றாத தாமிரபரணி நதிநீர் பாசனம்; அதிக சத்துள்ள வைக்கோல் மற்றும் வாழைத் தண்டு கழிவுகள் சீராகக் கிடைக்கும்.'
    },
    'Tenkasi': {
        'nameEn': 'Tenkasi',
        'nameTa': 'தென்காசி',
        'region': 'Western Ghats Border Basin',
        'regionTa': 'மேற்கு தொடர்ச்சி மலை எல்லை மண்டலம்',
        'soil': 'Fertile Alluvium & Red Loam',
        'soilTa': 'வளமான வண்டல் & செம்மண்',
        'topCrops': ['Paddy', 'Banana', 'Sugarcane'],
        'yieldMod': { 'Paddy': 1.14, 'Banana': 1.15, 'Sugarcane': 1.08, 'Coconut': 1.08, 'Cotton': 1.00, 'Groundnut': 1.00, 'Millets': 0.96, 'Maize': 1.00 },
        'priceMod': { 'Paddy': 1.06, 'Banana': 1.10, 'Sugarcane': 1.06, 'Coconut': 1.06, 'Cotton': 1.00, 'Groundnut': 1.00, 'Millets': 0.98, 'Maize': 1.00 },
        'advantageEn': 'Abundant mountain runoff and high fertility; banana residues and cane bagasse supply local agro-fiber and organic fertilizer producers.',
        'advantageTa': 'மலைச்சாரல் நீர் வளம்; வாழை நாரெடுத்தல் மற்றும் கரும்பு கழிவு இயற்கை உரம் தயாரிப்புக்கு நல்ல வருவாய் தருகிறது.'
    },
    'Kanyakumari': {
        'nameEn': 'Kanyakumari',
        'nameTa': 'கன்னியாகுமரி',
        'region': 'High Rainfall Coastal Strip',
        'regionTa': 'அதிக மழைப்பொழிவு கடலோர மண்டலம்',
        'soil': 'Deep Red Loam & Coastal Alluvium',
        'soilTa': 'ஆழ்ந்த செம்மண் & வண்டல்',
        'topCrops': ['Banana', 'Coconut', 'Paddy'],
        'yieldMod': { 'Banana': 1.22, 'Coconut': 1.20, 'Paddy': 1.08, 'Sugarcane': 0.98, 'Groundnut': 0.92, 'Cotton': 0.88, 'Millets': 0.88, 'Maize': 0.92 },
        'priceMod': { 'Banana': 1.16, 'Coconut': 1.15, 'Paddy': 1.04, 'Sugarcane': 1.00, 'Groundnut': 0.98, 'Cotton': 0.95, 'Millets': 0.96, 'Maize': 0.96 },
        'advantageEn': 'Highest rainfall district; premium banana leaves, stems, and coconut coir are processed into eco-tableware and horticultural coco-peat export blocks.',
        'advantageTa': 'அதிக மழைப்பொழிவு; வாழை நார், இலை மற்றும் தேங்காய் நார் ஆகியவை ஏற்றுமதித் தரம் வாய்ந்த கொக்கோ-பீட் மற்றும் கைவினைப் பொருட்களாக மாறுகின்றன.'
    },
    'Vellore': {
        'nameEn': 'Vellore',
        'nameTa': 'வேலூர்',
        'region': 'Northern Palar Basin',
        'regionTa': 'பாலாறு மண்டலம்',
        'soil': 'Sandy Clay Loam',
        'soilTa': 'மணல் கலந்த களிமண்',
        'topCrops': ['Groundnut', 'Sugarcane', 'Millets'],
        'yieldMod': { 'Groundnut': 1.15, 'Sugarcane': 1.06, 'Millets': 1.06, 'Paddy': 0.98, 'Cotton': 0.98, 'Banana': 0.94, 'Maize': 1.02, 'Coconut': 0.96 },
        'priceMod': { 'Groundnut': 1.10, 'Sugarcane': 1.04, 'Millets': 1.04, 'Paddy': 1.00, 'Cotton': 1.00, 'Banana': 0.96, 'Maize': 1.02, 'Coconut': 0.98 },
        'advantageEn': 'Leading oilseed tract; groundnut shells supply northern boiler clusters and wood-board particle composite plants.',
        'advantageTa': 'முக்கிய எண்ணெய் வித்துப் பகுதி; நிலக்கடலை ஓடுகள் வட மாவட்ட கொதிகலன்கள் மற்றும் துகள் பலகை ஆலைகளுக்கு விற்கப்படுகின்றன.'
    },
    'Ranipet': {
        'nameEn': 'Ranipet',
        'nameTa': 'இராணிப்பேட்டை',
        'region': 'Lower Palar River Valley',
        'regionTa': 'கீழ் பாலாற்று சமவெளி',
        'soil': 'Sandy Loam & Red Soil',
        'soilTa': 'மணல் கலந்த வண்டல் & செம்மண்',
        'topCrops': ['Sugarcane', 'Paddy', 'Groundnut'],
        'yieldMod': { 'Sugarcane': 1.10, 'Groundnut': 1.10, 'Paddy': 1.02, 'Millets': 1.04, 'Maize': 1.02, 'Cotton': 0.96, 'Banana': 0.94, 'Coconut': 0.98 },
        'priceMod': { 'Sugarcane': 1.06, 'Groundnut': 1.06, 'Paddy': 1.02, 'Millets': 1.02, 'Maize': 1.00, 'Cotton': 0.98, 'Banana': 0.96, 'Coconut': 0.98 },
        'advantageEn': 'Dense industrial belt; crop residues and cane bagasse are sought after by regional boiler installations and bio-energy units.',
        'advantageTa': 'தொழில்துறை மண்டலம்; பயிர் கழிவுகள் மற்றும் கரும்புச் சக்கை உள்ளூர் தொழிற்சாலை கொதிகலன்களுக்கு எரிபொருளாக விற்கப்படுகின்றன.'
    },
    'Tirupathur': {
        'nameEn': 'Tirupathur',
        'nameTa': 'திருப்பத்தூர்',
        'region': 'Javamadurai Valley',
        'regionTa': 'திருப்பத்தூர் சமவெளி',
        'soil': 'Red Loam & Sandy Soil',
        'soilTa': 'செம்மண் மற்றும் மணல்',
        'topCrops': ['Groundnut', 'Millets', 'Sugarcane'],
        'yieldMod': { 'Groundnut': 1.14, 'Millets': 1.12, 'Sugarcane': 1.04, 'Maize': 1.04, 'Paddy': 0.96, 'Cotton': 0.98, 'Banana': 0.92, 'Coconut': 0.95 },
        'priceMod': { 'Groundnut': 1.08, 'Millets': 1.06, 'Sugarcane': 1.02, 'Maize': 1.02, 'Paddy': 0.98, 'Cotton': 0.98, 'Banana': 0.94, 'Coconut': 0.96 },
        'advantageEn': 'Hill-fringed agro-valley; groundnut shells and millet stover provide fodder security and bio-compost raw materials.',
        'advantageTa': 'மலை சார்ந்த விவசாய சமவெளி; நிலக்கடலை ஓடுகள் மற்றும் தட்டைகள் கால்நடை தீவனமாகவும் இயற்கை உரமாகவும் பயன்படுகின்றன.'
    },
    'Tiruvannamalai': {
        'nameEn': 'Tiruvannamalai',
        'nameTa': 'திருவண்ணாமலை',
        'region': 'Northern Rainfed Plain',
        'regionTa': 'வட சமவெளி மண்டலம்',
        'soil': 'Red & Black Mixed Loam',
        'soilTa': 'சிவப்பு & கரிசல் மண்',
        'topCrops': ['Paddy', 'Groundnut', 'Sugarcane'],
        'yieldMod': { 'Groundnut': 1.16, 'Paddy': 1.08, 'Sugarcane': 1.08, 'Millets': 1.08, 'Maize': 1.04, 'Cotton': 1.00, 'Banana': 0.96, 'Coconut': 0.98 },
        'priceMod': { 'Groundnut': 1.10, 'Paddy': 1.04, 'Sugarcane': 1.04, 'Millets': 1.04, 'Maize': 1.02, 'Cotton': 1.00, 'Banana': 0.96, 'Coconut': 0.98 },
        'advantageEn': 'One of Tamil Nadu largest groundnut and rice belts; abundant straw and shells supply regional dairy farms and paper-board mills.',
        'advantageTa': 'நெல் மற்றும் நிலக்கடலை அதிகம் விளையும் மாவட்டம்; வைக்கோல் மற்றும் கடலை ஓடுகள் அட்டை ஆலைகளுக்கும் பால் பண்ணைகளுக்கும் அதிக வருமானம் தருகின்றன.'
    },
    'Kanchipuram': {
        'nameEn': 'Kanchipuram',
        'nameTa': 'காஞ்சிபுரம்',
        'region': 'Cheyyar & Palar Basin',
        'regionTa': 'செய்யாறு-பாலாறு மண்டலம்',
        'soil': 'Clayey & Alluvial Soil',
        'soilTa': 'களிமண் & வண்டல்',
        'topCrops': ['Paddy', 'Groundnut', 'Sugarcane'],
        'yieldMod': { 'Paddy': 1.10, 'Groundnut': 1.08, 'Sugarcane': 1.06, 'Millets': 1.00, 'Maize': 1.00, 'Banana': 0.98, 'Cotton': 0.96, 'Coconut': 1.02 },
        'priceMod': { 'Paddy': 1.06, 'Groundnut': 1.04, 'Sugarcane': 1.04, 'Millets': 1.00, 'Maize': 1.00, 'Banana': 0.98, 'Cotton': 0.98, 'Coconut': 1.02 },
        'advantageEn': 'Palar basin tank irrigation; paddy straw is procured in large volumes for Chennai livestock supply and mushroom spawn cultivation.',
        'advantageTa': 'பாலாறு பாசன சமவெளி; நெல் வைக்கோல் சென்னை நகரின் கால்நடை பண்ணைகளுக்கும் காளான் வளர்ப்புக்கும் மொத்தமாக விற்கப்படுகிறது.'
    },
    'Chengalpattu': {
        'nameEn': 'Chengalpattu',
        'nameTa': 'செங்கல்பட்டு',
        'region': 'Coastal Plains',
        'regionTa': 'கடலோர சமவெளி',
        'soil': 'Sandy Alluvium & Red Loam',
        'soilTa': 'மணல் கலந்த வண்டல் & செம்மண்',
        'topCrops': ['Paddy', 'Groundnut', 'Coconut'],
        'yieldMod': { 'Paddy': 1.06, 'Groundnut': 1.06, 'Coconut': 1.08, 'Sugarcane': 1.02, 'Millets': 0.98, 'Maize': 0.98, 'Banana': 1.00, 'Cotton': 0.94 },
        'priceMod': { 'Paddy': 1.05, 'Groundnut': 1.04, 'Coconut': 1.06, 'Sugarcane': 1.02, 'Millets': 1.00, 'Maize': 1.00, 'Banana': 1.02, 'Cotton': 0.96 },
        'advantageEn': 'Immediate metropolitan periphery; rapid direct monetization of straw, coir, and bagasse for organic gardening and nursery landscaping.',
        'advantageTa': 'பெருநகர எல்லைப் பகுதி; வைக்கோல், தேங்காய் நார் மற்றும் கரும்பு கழிவுகள் நர்சரி தோட்டங்களுக்கும் இயற்கை விவசாயிகளுக்கும் அதிக விலைக்கு விற்கப்படும்.'
    },
    'Tiruvallur': {
        'nameEn': 'Tiruvallur',
        'nameTa': 'திருவள்ளூர்',
        'region': 'Northern Coastal Agro Tract',
        'regionTa': 'வட கடலோர பகுதி',
        'soil': 'Sandy Clay Alluvium',
        'soilTa': 'மணல் களிமண் வண்டல்',
        'topCrops': ['Paddy', 'Sugarcane', 'Groundnut'],
        'yieldMod': { 'Paddy': 1.10, 'Sugarcane': 1.08, 'Groundnut': 1.06, 'Coconut': 1.04, 'Banana': 1.00, 'Millets': 0.98, 'Maize': 1.00, 'Cotton': 0.94 },
        'priceMod': { 'Paddy': 1.06, 'Sugarcane': 1.04, 'Groundnut': 1.04, 'Coconut': 1.04, 'Banana': 1.02, 'Millets': 1.00, 'Maize': 1.00, 'Cotton': 0.96 },
        'advantageEn': 'Well-irrigated northern delta tract; paddy straw bales directly supply peri-urban dairy herds and industrial packaging converters.',
        'advantageTa': 'நீர் பாசன வசதி கொண்ட பகுதி; நெல் வைக்கோல் சென்னை பால் பண்ணைகளுக்கும் சூழல் பேக்கிங் நிறுவனங்களுக்கும் உடனுக்குடன் விற்கப்படும்.'
    },
    'Chennai': {
        'nameEn': 'Chennai',
        'nameTa': 'சென்னை',
        'region': 'Urban Metropolitan Agro Fringe',
        'regionTa': 'பெருநகர விளிம்பு மண்டலம்',
        'soil': 'Sandy Coastal Soil',
        'soilTa': 'மணல் கலந்த கடற்கரை மண்',
        'topCrops': ['Paddy', 'Coconut', 'Banana'],
        'yieldMod': { 'Paddy': 1.00, 'Coconut': 1.08, 'Banana': 1.00, 'Groundnut': 0.95, 'Sugarcane': 0.95, 'Millets': 0.92, 'Maize': 0.92, 'Cotton': 0.88 },
        'priceMod': { 'Paddy': 1.08, 'Coconut': 1.10, 'Banana': 1.08, 'Groundnut': 1.02, 'Sugarcane': 1.00, 'Millets': 1.02, 'Maize': 1.02, 'Cotton': 0.95 },
        'advantageEn': 'High-density urban consumer and nursery hub; organic crop residues command top retail prices for rooftop gardens and bio-mulch.',
        'advantageTa': 'மாநகர நுகர்வோர் மற்றும் நர்சரி சந்தை; பயிர் கழிவுகள் மாடித் தோட்டங்கள் மற்றும் அழகு தாவர வளர்ப்புக்கு அதிக சில்லறை விலையில் விற்பனையாகின்றன.'
    }
}

print(f"Total Tamil Nadu Districts configured: {len(ALL_TAMILNADU_DISTRICTS)}")
assert len(ALL_TAMILNADU_DISTRICTS) == 38, f"Expected 38 districts, got {len(ALL_TAMILNADU_DISTRICTS)}"

# Crops Configuration
CROPS_CONFIG = {
    'Groundnut': {
        'surplus': 'Groundnut Shells',
        'duration_base': 115,
        'yield_base': 2.0122,
        'surplus_base': 0.8102,
        'profit_main_base': 100403.96,
        'profit_surplus_base': 1203.15,
        'soils': ['Red Sandy Loam', 'Sandy Clay Loam', 'Laterite & Red Sandy Loam']
    },
    'Cotton': {
        'surplus': 'Cotton Stalks',
        'duration_base': 164,
        'yield_base': 1.9958,
        'surplus_base': 3.9957,
        'profit_main_base': 109639.43,
        'profit_surplus_base': 7969.13,
        'soils': ['Black Cotton Soil', 'Deep Black Cotton Soil', 'Black Cotton & Red Loam']
    },
    'Sugarcane': {
        'surplus': 'Sugarcane Bagasse & Trash',
        'duration_base': 332,
        'yield_base': 74.0117,
        'surplus_base': 22.2924,
        'profit_main_base': 233291.84,
        'profit_surplus_base': 22186.25,
        'soils': ['Clayey Alluvial Loam', 'Coastal Alluvium & Deep Clay', 'Alluvial River Basin Soil']
    },
    'Paddy': {
        'surplus': 'Paddy Straw',
        'duration_base': 124,
        'yield_base': 4.9331,
        'surplus_base': 5.9019,
        'profit_main_base': 107975.84,
        'profit_surplus_base': 14664.81,
        'soils': ['Alluvial River Basin Soil', 'Cauvery Alluvial Loam', 'Heavy Alluvial Clay']
    },
    'Banana': {
        'surplus': 'Banana Pseudo-Stem & Leaves',
        'duration_base': 319,
        'yield_base': 42.5117,
        'surplus_base': 21.2403,
        'profit_main_base': 533074.48,
        'profit_surplus_base': 36914.40,
        'soils': ['Cauvery Alluvial Loam', 'Rich Alluvium & Forest Loam', 'Deep Red Loam & Coastal Alluvium']
    },
    'Millets': {
        'surplus': 'Millet Fodder & Straw',
        'duration_base': 87,
        'yield_base': 1.5022,
        'surplus_base': 2.2576,
        'profit_main_base': 41409.99,
        'profit_surplus_base': 4493.87,
        'soils': ['Red Sandy Loam', 'Red Loamy Soil', 'Red & Black Mixed Loam']
    },
    'Maize': {
        'surplus': 'Maize Stalks & Cobs',
        'duration_base': 110,
        'yield_base': 5.5000,
        'surplus_base': 6.8000,
        'profit_main_base': 125000.00,
        'profit_surplus_base': 12240.00,
        'soils': ['Deep Black Soil', 'Red Loamy Soil', 'Clayey Loam & Red Soil']
    },
    'Coconut': {
        'surplus': 'Coconut Husk & Fronds',
        'duration_base': 365,
        'yield_base': 12.0000,
        'surplus_base': 5.2000,
        'profit_main_base': 210000.00,
        'profit_surplus_base': 18500.00,
        'soils': ['Coastal Alluvium & Saline Loam', 'Black Cotton & Red Loam', 'Deep Red Loam & Coastal Alluvium']
    }
}

# 1. Synthesize Comprehensive Tamil Nadu Training Dataset
random.seed(42)
np.random.seed(42)

records = []
base_date = datetime(2025, 1, 1)

# Generate 100 rows per district across all 8 crops = 3,800 records
for dist_key, dist in ALL_TAMILNADU_DISTRICTS.items():
    for i in range(100):
        crop_key = random.choice(list(CROPS_CONFIG.keys()))
        crop_info = CROPS_CONFIG[crop_key]
        
        # Area in hectares (0.5 to 25 ha)
        ha = round(random.uniform(0.5, 25.0), 2)
        
        # Planted Date spread across 2 years
        plant_dt = base_date + timedelta(days=random.randint(0, 700))
        duration = crop_info['duration_base'] + random.randint(-5, 5)
        harvest_dt = plant_dt + timedelta(days=duration)
        
        # District multipliers
        y_mod = dist['yieldMod'].get(crop_key, 1.0) * random.uniform(0.96, 1.04)
        p_mod = dist['priceMod'].get(crop_key, 1.0) * random.uniform(0.96, 1.04)
        
        expected_yield = round(ha * crop_info['yield_base'] * y_mod, 2)
        surplus_qty = round(ha * crop_info['surplus_base'] * y_mod, 2)
        profit_main = round(ha * crop_info['profit_main_base'] * y_mod * p_mod, 2)
        profit_surplus = round(ha * crop_info['profit_surplus_base'] * y_mod * p_mod, 2)
        
        records.append({
            'Crop': crop_key,
            'District': dist_key,
            'Region': dist['region'],
            'Soil_Type': dist['soil'],
            'Planted_Quantity_Hectares': ha,
            'Planted_Date': plant_dt.strftime('%Y-%m-%d'),
            'Expected_Harvest_Date': harvest_dt.strftime('%Y-%m-%d'),
            'Duration_Days': duration,
            'Expected_Yield_Tons': expected_yield,
            'Surplus_Item': crop_info['surplus'],
            'Surplus_Quantity_Tons': surplus_qty,
            'Expected_Profit_Main_INR': profit_main,
            'Expected_Profit_Surplus_INR': profit_surplus
        })

df = pd.DataFrame(records)
print(f"Generated DataFrame shape: {df.shape}")

# Save generated dataset
DATASET_PATH = 'crop_ai_location_dataset.csv'
df.to_csv(DATASET_PATH, index=False)
print(f"Saved dataset to {DATASET_PATH}")

# 2. Train Multi-Target Gradient Boosting Regressors
X_raw = df[['Crop', 'District', 'Planted_Quantity_Hectares', 'Duration_Days']].copy()
X = pd.get_dummies(X_raw, columns=['Crop', 'District'], drop_first=False)
feature_names = list(X.columns)
print(f"Total engineered features: {len(feature_names)}")

targets = [
    'Expected_Yield_Tons',
    'Surplus_Quantity_Tons',
    'Expected_Profit_Main_INR',
    'Expected_Profit_Surplus_INR'
]

models = {}
metrics_summary = {}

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
    print(f"Target: {target:30s} | R²: {r2:.4f} | MAE: {mae:10.2f}")

# 3. Export Models
model_bundle = {
    'models': models,
    'feature_names': feature_names,
    'targets': targets,
    'districts': list(ALL_TAMILNADU_DISTRICTS.keys()),
    'algorithm': 'GradientBoostingRegressor',
    'metrics': metrics_summary
}

dirs_to_save = [
    os.path.join(os.path.dirname(__file__), 'backend'),
    os.path.join(os.path.dirname(__file__), 'ml')
]

for d in dirs_to_save:
    os.makedirs(d, exist_ok=True)
    joblib.dump(model_bundle, os.path.join(d, 'gb_models.joblib'))
    joblib.dump(model_bundle, os.path.join(d, 'crop_gradient_boosting_model.joblib'))
    print(f"Saved model bundles to {d}")

# 4. Export JSON Metadata
crop_stats = {}
for crop, g in df.groupby('Crop'):
    crop_stats[crop] = {
        'avg_duration_days': int(round(g['Duration_Days'].mean())),
        'yield_per_hectare': float(round((g['Expected_Yield_Tons'] / g['Planted_Quantity_Hectares']).mean(), 4)),
        'surplus_per_hectare': float(round((g['Surplus_Quantity_Tons'] / g['Planted_Quantity_Hectares']).mean(), 4)),
        'profit_main_per_hectare': float(round((g['Expected_Profit_Main_INR'] / g['Planted_Quantity_Hectares']).mean(), 2)),
        'profit_surplus_per_hectare': float(round((g['Expected_Profit_Surplus_INR'] / g['Planted_Quantity_Hectares']).mean(), 2)),
        'surplus_item': g['Surplus_Item'].iloc[0]
    }

json_metadata = {
    'algorithm': 'GradientBoostingRegressor',
    'location_aware': True,
    'total_districts': len(ALL_TAMILNADU_DISTRICTS),
    'features_count': len(feature_names),
    'feature_names': feature_names,
    'targets': targets,
    'metrics': metrics_summary,
    'crop_stats': crop_stats,
    'district_intelligence': ALL_TAMILNADU_DISTRICTS
}

for d in dirs_to_save:
    with open(os.path.join(d, 'gb_model_params.json'), 'w', encoding='utf-8') as f:
        json.dump(json_metadata, f, indent=2, ensure_ascii=False)
    with open(os.path.join(d, 'crop_model_params.json'), 'w', encoding='utf-8') as f:
        json.dump(json_metadata, f, indent=2, ensure_ascii=False)

print("\nModel parameters and 38 district metadata exported successfully!")

