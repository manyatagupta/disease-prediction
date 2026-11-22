"""
Symptom Categorization & Clinical Taxonomy Engine
Classifies 377 symptoms into anatomical body systems and clinical presentation domains.
"""

BODY_SYSTEM_CATEGORIES = [
    {
        'id': 'all',
        'name': 'All Biomarkers',
        'icon': 'fa-solid fa-layer-group',
        'color': 'indigo'
    },
    {
        'id': 'resp',
        'name': 'Respiratory & ENT',
        'icon': 'fa-solid fa-lungs',
        'color': 'teal',
        'keywords': [
            'breath', 'cough', 'sputum', 'lung', 'wheez', 'throat', 'chok', 'nasal',
            'sneeze', 'sinus', 'pleur', 'stridor', 'respiratory', 'nose', 'smell',
            'voice', 'hoarse', 'swallow', 'ear', 'hearing'
        ]
    },
    {
        'id': 'cardio',
        'name': 'Cardiovascular',
        'icon': 'fa-solid fa-heart-pulse',
        'color': 'rose',
        'keywords': [
            'chest', 'heart', 'pulse', 'palpitation', 'blood pressure', 'vein',
            'vascular', 'cyanosis', 'syncope', 'angina'
        ]
    },
    {
        'id': 'gi',
        'name': 'Digestive & GI',
        'icon': 'fa-solid fa-utensils',
        'color': 'amber',
        'keywords': [
            'abdomin', 'stomach', 'belly', 'bowel', 'stool', 'diarrhea', 'nausea',
            'vomit', 'acid', 'reflux', 'bloat', 'constipat', 'jaundice', 'liver',
            'appetite', 'epigastric', 'rectal', 'anus', 'digestive', 'flatulen', 'gas', 'taste'
        ]
    },
    {
        'id': 'musculo',
        'name': 'Musculoskeletal',
        'icon': 'fa-solid fa-bone',
        'color': 'orange',
        'keywords': [
            'joint', 'bone', 'muscle', 'spine', 'back', 'knee', 'shoulder', 'neck',
            'stiff', 'limb', 'cramp', 'arthrit', 'tendon', 'leg', 'hip', 'elbow',
            'arm', 'foot', 'ankle', 'hand', 'wrist', 'flank', 'side pain'
        ]
    },
    {
        'id': 'neuro',
        'name': 'Neurological & Mind',
        'icon': 'fa-solid fa-brain',
        'color': 'purple',
        'keywords': [
            'head', 'dizzy', 'dizziness', 'tremor', 'seizure', 'paralys', 'numb',
            'tingl', 'vision', 'speech', 'sleep', 'insomnia', 'confus', 'memory',
            'faint', 'coma', 'vertigo', 'neural', 'psych', 'depress', 'anxiety',
            'light', 'sound', 'emotional', 'sensory'
        ]
    },
    {
        'id': 'derm',
        'name': 'Dermatology & Skin',
        'icon': 'fa-solid fa-hand-dots',
        'color': 'pink',
        'keywords': [
            'skin', 'rash', 'itch', 'boil', 'blister', 'acne', 'peel', 'hair',
            'nail', 'ulcer', 'eczem', 'hive', 'lesion', 'pigment', 'bruis', 'spot',
            'dry skin', 'warts'
        ]
    },
    {
        'id': 'uro',
        'name': 'Urological & Renal',
        'icon': 'fa-solid fa-droplet',
        'color': 'cyan',
        'keywords': [
            'urin', 'bladder', 'kidney', 'scrotum', 'testic', 'groin', 'prostate',
            'penis', 'vagina', 'pelvic', 'menses', 'menstrua', 'urethra'
        ]
    },
    {
        'id': 'general',
        'name': 'General & Systemic',
        'icon': 'fa-solid fa-shield-virus',
        'color': 'emerald',
        'keywords': []
    }
]

CLINICAL_PRESETS = [
    {
        'id': 'cold_flu',
        'label': 'Cold & Influenza',
        'icon': 'fa-solid fa-temperature-arrow-up',
        'symptoms': ['Fever', 'Cough', 'Fatigue', 'Headache', 'Chills', 'Nasal Congestion']
    },
    {
        'id': 'cardiac',
        'label': 'Cardiac Discomfort',
        'icon': 'fa-solid fa-heart-crack',
        'symptoms': ['Sharp Chest Pain', 'Shortness Of Breath', 'Palpitations', 'Dizziness']
    },
    {
        'id': 'gastric',
        'label': 'Digestive Disturbance',
        'icon': 'fa-solid fa-apple-whole',
        'symptoms': ['Sharp Abdominal Pain', 'Vomiting', 'Nausea', 'Diarrhea', 'Stomach Bloating']
    },
    {
        'id': 'migraine',
        'label': 'Headache & Migraine',
        'icon': 'fa-solid fa-bolt',
        'symptoms': ['Headache', 'Dizziness', 'Sensitivity To Light', 'Sensitivity To Sound', 'Nausea']
    }
]


def classify_symptom(symptom_name):
    """
    Classifies a symptom name into its primary body system category id.
    """
    name_lower = symptom_name.lower()
    for cat in BODY_SYSTEM_CATEGORIES:
        kws = cat.get('keywords', [])
        if kws and any(kw in name_lower for kw in kws):
            return cat['id']
    return 'general'


def get_categorized_symptoms_data(symptoms_queryset):
    """
    Enriches a queryset of symptoms with category metadata and builds category counts.
    Returns:
      - categorized_symptoms: list of objects with .id, .name, .category
      - categories: list of categories with dynamic counts
      - presets: list of clinical preset packages
    """
    categorized_symptoms = []
    category_counts = {cat['id']: 0 for cat in BODY_SYSTEM_CATEGORIES}
    total_count = 0

    for s in symptoms_queryset:
        cat_id = classify_symptom(s.name)
        categorized_symptoms.append({
            'id': s.id,
            'name': s.name,
            'category': cat_id
        })
        category_counts[cat_id] = category_counts.get(cat_id, 0) + 1
        total_count += 1

    category_counts['all'] = total_count

    categories_with_counts = []
    for cat in BODY_SYSTEM_CATEGORIES:
        cat_copy = dict(cat)
        cat_copy['count'] = category_counts.get(cat['id'], 0)
        categories_with_counts.append(cat_copy)

    return categorized_symptoms, categories_with_counts, CLINICAL_PRESETS
