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
