"""
Comparative Differential Diagnostic Matrix Engine
Computes side-by-side symptom alignment, hallmark feature profiling,
pertinent negative identification, and confirmatory diagnostic roadmaps
across top differential clinical conditions.
"""

# Domain-specific clinical knowledge for diagnostic differentiation
DIAGNOSTIC_KNOWLEDGE_BASE = {
    'cardiovascular': {
        'keywords': ['heart', 'cardiac', 'angina', 'infarction', 'coronary', 'hypertension', 'pericarditis', 'arrhythmia', 'valve', 'aortic', 'ischemia', 'endocarditis'],
        'system': 'Cardiovascular System',
        'hallmarks': ['chest pain', 'sharp chest pain', 'chest tightness', 'shortness of breath', 'palpitations', 'cold extremities', 'dizziness', 'sweating'],
        'distinguishing_factor': 'Exertional trigger, substernal pressure radiating to jaw/left arm, relief with rest or nitrates, associated diaphoresis.',
        'tests': ['12-Lead Electrocardiogram (ECG)', 'High-Sensitivity Cardiac Troponin-I/T', 'Echocardiogram (Transthoracic)', 'Lipid Profile & hs-CRP'],
        'specialist': 'Cardiologist'
    },
    'respiratory': {
        'keywords': ['lung', 'bronch', 'pneumonia', 'asthma', 'copd', 'pleur', 'respiratory', 'cough', 'throat', 'pharynx', 'sinus', 'influenza', 'cold', 'rhinitis'],
        'system': 'Respiratory & Pulmonology',
        'hallmarks': ['cough', 'shortness of breath', 'wheezing', 'sputum', 'sore throat', 'nasal congestion', 'fever', 'chills', 'chest tightness'],
        'distinguishing_factor': 'Auscultatory crackles or wheezes, purulent sputum production, pleuritic respiratory variation, upper airway mucosal injection.',
        'tests': ['Chest Radiograph (PA/Lateral X-ray)', 'Spirometry / Pulmonary Function Test', 'Pulse Oximetry / Arterial Blood Gas (ABG)', 'Respiratory Multiplex Viral/Bacterial PCR Panel'],
        'specialist': 'Pulmonologist / ENT'
    },
    'gastrointestinal': {
        'keywords': ['gastro', 'stomach', 'bowel', 'diverticul', 'colitis', 'gerd', 'reflux', 'ulcer', 'gastritis', 'liver', 'hepat', 'cholecyst', 'pancreat', 'appendic', 'hernia', 'intestinal'],
        'system': 'Gastroenterology & Digestive',
        'hallmarks': ['sharp abdominal pain', 'nausea', 'vomiting', 'diarrhea', 'bloating', 'constipation', 'acid reflux', 'loss of appetite', 'stomach burning'],
        'distinguishing_factor': 'Temporal correlation with food ingestion, focal peritoneal rebound or tenderness, altered bowel motility, epigastric pyrosis.',
        'tests': ['Abdominal Ultrasound / Contrast-Enhanced CT', 'Esophagogastroduodenoscopy (EGD)', 'Comprehensive Metabolic Panel (CMP) & LFTs', 'Serum Amylase & Lipase'],
        'specialist': 'Gastroenterologist'
    },
    'neurological': {
        'keywords': ['migraine', 'headache', 'concussion', 'stroke', 'seizure', 'epilep', 'neuropathy', 'vertigo', 'neural', 'brain', 'cranial', 'paralysis', 'encephal'],
        'system': 'Neurology & CNS',
        'hallmarks': ['headache', 'dizziness', 'nausea', 'photophobia', 'phonophobia', 'blurred vision', 'numbness', 'tremor', 'confusion', 'loss of balance'],
        'distinguishing_factor': 'Focal neurological deficits, cranial nerve asymmetry, postural exacerbation, photophobia/aura preceding cephalalgia.',
        'tests': ['Brain Magnetic Resonance Imaging (MRI) with DWI', 'Non-Contrast Head CT Scan', 'Electroencephalogram (EEG)', 'Carotid Doppler Ultrasound'],
        'specialist': 'Neurologist'
    },
    'psychiatric_psychosomatic': {
        'keywords': ['panic', 'anxiety', 'depress', 'somatoform', 'bipolar', 'psych', 'neurosis', 'stress', 'insomnia', 'phobia'],
        'system': 'Psychiatry & Behavioral Medicine',
        'hallmarks': ['palpitations', 'shortness of breath', 'chest tightness', 'dizziness', 'tremor', 'anxiety and nervousness', 'insomnia', 'fatigue', 'sweating'],
        'distinguishing_factor': 'Sudden episodic surge of intense apprehension peaking within minutes, autonomic hyperarousal without objective ischemic ECG or cardiac biomarker abnormalities.',
        'tests': ['Clinical Psychiatric Evaluation (DSM-5 / GAD-7)', 'Thyroid Stimulating Hormone (TSH / FT4)', 'Toxicology & Substance Screen', '12-Lead Holter ECG (Rule out Arrhythmia)'],
        'specialist': 'Psychiatrist / Psychologist'
    },
    'endocrine_metabolic': {
        'keywords': ['diabet', 'thyroid', 'hyperthyroid', 'hypothyroid', 'adrenal', 'cushing', 'addison', 'gout', 'metabolic'],
        'system': 'Endocrinology & Metabolism',
        'hallmarks': ['excessive thirst', 'frequent urination', 'fatigue', 'weight loss', 'weight gain', 'joint pain', 'muscle weakness', 'chills'],
        'distinguishing_factor': 'Insidious metabolic dysregulation with glycemic/hormonal fluctuations, polyuria/polydipsia, distinct from acute structural or infectious insults.',
        'tests': ['Fasting Blood Glucose & Glycated Hemoglobin (HbA1c)', 'Complete Thyroid Profile (TSH, FT3, FT4)', 'Serum Electrolytes, BUN & Creatinine', 'Serum Uric Acid & Lipid Panel'],
        'specialist': 'Endocrinologist'
    },
    'dermatological': {
        'keywords': ['dermat', 'eczema', 'psoriasis', 'rash', 'acne', 'lichen', 'urticaria', 'erythema', 'pruritus', 'melanoma', 'keratosis', 'tinea', 'fungal'],
        'system': 'Dermatology & Integumentary',
        'hallmarks': ['skin rash', 'itching', 'redness', 'dry skin', 'skin peeling', 'blister', 'lesion', 'skin discoloration'],
        'distinguishing_factor': 'Morphological lesion pattern (maculopapular vs vesicular), specific dermatomal or intertriginous distribution, absence of visceral signs.',
        'tests': ['Dermoscopy & Clinical Photography', 'Skin Scraping & KOH Mount (Fungal)', 'Patch / IgE Allergy Panel', 'Skin Punch Biopsy & Histopathology'],
        'specialist': 'Dermatologist'
    },
    'musculoskeletal': {
        'keywords': ['arthrit', 'sprain', 'strain', 'fracture', 'joint', 'bursitis', 'tendon', 'fibromyalgia', 'osteo', 'spine', 'back pain', 'myalgia'],
        'system': 'Musculoskeletal & Orthopedics',
        'hallmarks': ['joint pain', 'muscle pain', 'stiffness', 'swelling', 'reduced range of motion', 'back pain', 'muscle weakness'],
        'distinguishing_factor': 'Mechanical exacerbation on joint loading or palpation, morning stiffness > 30 minutes, focal periarticular edema, intact neurovascular status.',
        'tests': ['Plain Radiography (X-Ray) of Affected Joints', 'Serum Uric Acid & Rheumatoid Factor (RF)', 'Erythrocyte Sedimentation Rate (ESR) & hs-CRP', 'Musculoskeletal Ultrasound / MRI'],
        'specialist': 'Orthopedist / Rheumatologist'
    },
    'urological': {
        'keywords': ['cystitis', 'kidney', 'renal', 'nephr', 'urinary', 'prostate', 'bladder', 'calculus', 'stone', 'pyelonephrit'],
        'system': 'Nephrology & Urology',
        'hallmarks': ['burning urination', 'frequent urination', 'flank pain', 'fever', 'chills', 'hematuria', 'pelvic pain'],
        'distinguishing_factor': 'Costovertebral angle (CVA) tenderness, dysuria with microhematuria, urgency/frequency syndrome without respiratory/cutaneous involvement.',
        'tests': ['Urinalysis & Urine Microscopy', 'Quantitative Urine Culture & Sensitivity', 'Renal Ultrasound / Non-contrast CT KUB', 'Serum Creatinine & Blood Urea Nitrogen (BUN)'],
        'specialist': 'Urologist / Nephrologist'
    },
    'infectious_systemic': {
        'keywords': ['infection', 'fever', 'sepsis', 'malaria', 'dengue', 'typhoid', 'viral', 'bacterial', 'mononucleosis', 'disease'],
        'system': 'Infectious Diseases & Immunology',
        'hallmarks': ['fever', 'chills', 'fatigue', 'malaise', 'headache', 'sweats', 'loss of appetite', 'body aches'],
        'distinguishing_factor': 'Biphasic fever curve, generalized lymphadenopathy, leukocytosis or shift to immature granulocytes on differential.',
        'tests': ['Complete Blood Count (CBC) with Differential', 'Blood Cultures (Aerobic & Anaerobic)', 'Serum Lactate & Procalcitonin', 'Targeted Serological / PCR Assays'],
        'specialist': 'Infectious Disease Specialist'
    }
}


def infer_clinical_domain(disease_name):
    """
    Identifies the primary clinical domain and pathophysiological profile for a condition.
    """
    name_lower = (disease_name or '').lower()
    for domain_id, profile in DIAGNOSTIC_KNOWLEDGE_BASE.items():
        if any(kw in name_lower for kw in profile['keywords']):
            return domain_id, profile

    # Default general internal medicine profile
    return 'general', {
        'system': 'General Internal Medicine',
        'hallmarks': ['fatigue', 'malaise', 'discomfort', 'fever', 'weakness'],
        'distinguishing_factor': 'Constitutional presentation requiring systematic multi-organ baseline screening and longitudinal observation.',
        'tests': ['Complete Blood Count (CBC)', 'Comprehensive Metabolic Panel (CMP)', 'Baseline Urinalysis', 'Clinical Vital Signs Monitoring'],
        'specialist': 'General Physician / Internist'
    }


def compute_symptom_match_status(user_symptom, domain_hallmarks, disease_name):
    """
    Evaluates whether an individual user symptom represents a core/primary hallmark,
    secondary overlap, or atypical finding for a candidate disease.
    """
    user_s_lower = user_symptom.lower().strip()
    disease_lower = disease_name.lower().strip()

    # Direct match in hallmark symptoms
    for h in domain_hallmarks:
        h_lower = h.lower()
        if user_s_lower in h_lower or h_lower in user_s_lower:
            return 'primary', 'Core Hallmark'

    # Partial / keyword association with disease name
    tokens = [t for t in user_s_lower.split() if len(t) > 3]
    if any(t in disease_lower for t in tokens):
        return 'primary', 'Direct Diagnostic'

    # Secondary overlap
    secondary_broad_markers = ['fatigue', 'headache', 'malaise', 'nausea', 'weakness', 'fever', 'dizziness', 'chills']
    if any(m in user_s_lower for m in secondary_broad_markers):
        return 'secondary', 'Constitutional Overlap'

    return 'non_typical', 'Non-Typical / Incidental'


def build_differential_matrix(selected_symptoms, top_candidates, all_symptoms=None):
    """
    Constructs the comparative differential diagnostic matrix:
    - Side-by-side symptom coverage
    - Hallmark symptom fingerprints
    - Pertinent negative indicators (ruling out/in)
    - Distinguishing clinical factors
    - Diagnostic laboratory & imaging roadmap
    """
    if not top_candidates:
        return None

    # Limit to top 3 differential candidates for clear clinical comparison
    candidates = top_candidates[:3]
    primary_candidate = candidates[0]
    primary_name = str(primary_candidate.get('name', 'Primary Condition'))

    candidate_profiles = []
    for c in candidates:
        c_name = str(c.get('name', 'Condition'))
        domain_id, domain_data = infer_clinical_domain(c_name)
        
        # Calculate symptom alignment metrics
        matching_symptoms = []
        hallmark_hits = 0
        
        for sym in selected_symptoms:
            status, label = compute_symptom_match_status(sym, domain_data['hallmarks'], c_name)
            if status in ['primary', 'secondary']:
                matching_symptoms.append(str(sym))
            if status == 'primary':
                hallmark_hits += 1

        match_count = int(len(matching_symptoms))
        total_selected = max(1, len(selected_symptoms))
        match_rate = float(round((match_count / total_selected) * 100, 1))

        # Identify pertinent negatives: hallmark symptoms of this disease that the patient does NOT report
        user_syms_lower = [str(s).lower() for s in selected_symptoms]
        pertinent_negatives = []
        for h in domain_data['hallmarks']:
            h_lower = h.lower()
            if not any(h_lower in u or u in h_lower for u in user_syms_lower):
                pertinent_negatives.append(str(h).title())

        candidate_profiles.append({
            'name': c_name,
            'confidence': float(c.get('confidence', 0.0)),
            'severity': str(c.get('severity', 'Moderate')),
            'specialist': str(c.get('specialist') or domain_data['specialist']),
            'system': str(domain_data['system']),
            'distinguishing_factor': str(domain_data['distinguishing_factor']),
            'tests': [str(t) for t in domain_data['tests']],
            'match_rate': match_rate,
            'match_count': match_count,
            'matching_symptoms': matching_symptoms,
            'hallmark_hits': int(hallmark_hits),
            'pertinent_negatives': pertinent_negatives[:3],  # Top 3 pertinent negatives
            'is_primary': bool(c_name == primary_name)
        })

    # Build Side-by-Side Symptom Alignment Matrix Table
    # Rows: User's reported symptoms
    # Columns: Candidate 1, Candidate 2, Candidate 3
    symptom_alignment_rows = []
    for sym in selected_symptoms:
        candidate_evaluations = []
        for prof in candidate_profiles:
            domain_id, domain_data = infer_clinical_domain(prof['name'])
            status, label = compute_symptom_match_status(sym, domain_data['hallmarks'], prof['name'])
            candidate_evaluations.append({
                'candidate_name': str(prof['name']),
                'status': str(status),  # 'primary', 'secondary', 'non_typical'
                'label': str(label)
            })
        
        symptom_alignment_rows.append({
            'symptom': str(sym),
            'evaluations': candidate_evaluations
        })

    # Build Executive Comparative Clinical Summary
    # Explaining why candidate 1 was ranked above candidate 2 & 3
    if len(candidate_profiles) > 1:
        c1 = candidate_profiles[0]
        c2 = candidate_profiles[1]
        c3 = candidate_profiles[2] if len(candidate_profiles) > 2 else None

        reasoning = (
            f"The primary diagnosis of **{c1['name']}** is supported by a {c1['match_rate']}% symptom concordance "
            f"and strong alignment with {c1['system']} hallmarks ({', '.join(c1['matching_symptoms'][:3]) or 'observed biomarkers'}). "
            f"In contrast, **{c2['name']}** ({c2['confidence']}%) represents a critical differential; however, "
            f"the absence of key hallmark presentations such as *{', '.join(c2['pertinent_negatives'][:2]) or 'typical acute signs'}* "
            f"reduces its relative clinical likelihood."
        )
        if c3:
            reasoning += (
                f" Furthermore, **{c3['name']}** ({c3['confidence']}%) ranks as a tertiary differential "
                f"accounting for fewer focal features."
            )
    else:
        reasoning = f"Clinical profile aligns with **{primary_name}** as the primary diagnostic focus."

    return {
        'candidates': candidate_profiles,
        'symptom_alignment_rows': symptom_alignment_rows,
        'executive_summary': reasoning,
        'candidate_count': len(candidate_profiles)
    }
