"""
Medication Safety & Clinical Contraindication Engine
Evaluates condition-drug contraindications, adverse drug-disease interactions,
food/dietary cautions, and safe therapeutic alternatives.
"""

# Standardized Clinical Medication Catalog
MEDICATION_CATALOG = [
    # Analgesics & NSAIDs
    {
        'id': 'ibuprofen',
        'name': 'Ibuprofen',
        'brand': 'Advil, Motrin',
        'class': 'NSAID (Non-Selective)',
        'description': 'Non-steroidal anti-inflammatory drug used for fever, mild-to-moderate pain, and inflammatory conditions.',
        'common_uses': ['Headache', 'Arthritis', 'Fever', 'Muscle Pain']
    },
    {
        'id': 'naproxen',
        'name': 'Naproxen',
        'brand': 'Aleve',
        'class': 'NSAID (Non-Selective)',
        'description': 'Longer-acting non-steroidal anti-inflammatory for joint and musculoskeletal pain.',
        'common_uses': ['Joint Pain', 'Sprain', 'Tendonitis', 'Back Pain']
    },
    {
        'id': 'aspirin',
        'name': 'Aspirin (Acetylsalicylic Acid)',
        'brand': 'Bayer, Ecotrin',
        'class': 'Salicylate / Antiplatelet / NSAID',
        'description': 'Antiplatelet and anti-inflammatory agent used in secondary cardiovascular prevention and analgesia.',
        'common_uses': ['Cardiovascular Protection', 'Pain', 'Fever', 'Angina']
    },
    {
        'id': 'ketorolac',
        'name': 'Ketorolac',
        'brand': 'Toradol',
        'class': 'Potent NSAID',
        'description': 'High-potency non-steroidal analgesic indicated only for short-term management of acute severe pain.',
        'common_uses': ['Severe Acute Pain', 'Postoperative Pain']
    },
    {
        'id': 'acetaminophen',
        'name': 'Acetaminophen / Paracetamol',
        'brand': 'Tylenol, Panadol',
        'class': 'Non-Opioid Analgesic / Antipyretic',
        'description': 'Centrally acting analgesic and fever reducer with minimal gastric mucosal irritation.',
        'common_uses': ['Mild to Moderate Pain', 'Fever', 'Headache', 'Osteoarthritis']
    },
    {
        'id': 'tramadol',
        'name': 'Tramadol',
        'brand': 'Ultram',
        'class': 'Atypical Opioid Analgesic',
        'description': 'Centrally acting synthetic opioid and SNRI used for moderate-to-moderately severe pain.',
        'common_uses': ['Chronic Pain', 'Moderate Pain', 'Neuropathic Pain']
    },

    # Cardiovascular & Antihypertensives
    {
        'id': 'lisinopril',
        'name': 'Lisinopril',
        'brand': 'Prinivil, Zestril',
        'class': 'ACE Inhibitor',
        'description': 'Angiotensin-converting enzyme inhibitor used for hypertension, heart failure, and post-MI recovery.',
        'common_uses': ['Hypertension', 'Heart Failure', 'Renal Protection in Diabetes']
    },
    {
        'id': 'losartan',
        'name': 'Losartan',
        'brand': 'Cozaar',
        'class': 'Angiotensin II Receptor Blocker (ARB)',
        'description': 'Antihypertensive blocking angiotensin II receptors, indicated for hypertension and diabetic nephropathy.',
        'common_uses': ['Hypertension', 'Diabetic Nephropathy']
    },
    {
        'id': 'amlodipine',
        'name': 'Amlodipine',
        'brand': 'Norvasc',
        'class': 'Dihydropyridine Calcium Channel Blocker',
        'description': 'Peripheral arterial vasodilator used in systemic hypertension and chronic stable angina.',
        'common_uses': ['Hypertension', 'Angina Pectoris', 'Coronary Artery Disease']
    },
    {
        'id': 'metoprolol',
        'name': 'Metoprolol',
        'brand': 'Lopressor, Toprol XL',
        'class': 'Cardioselective Beta-1 Blocker',
        'description': 'Selective beta-1 antagonist for hypertension, angina, and heart rate control.',
        'common_uses': ['Hypertension', 'Angina', 'Arrhythmia', 'Heart Failure']
    },
    {
        'id': 'propranolol',
        'name': 'Propranolol',
        'brand': 'Inderal',
        'class': 'Non-Selective Beta Blocker',
        'description': 'Non-selective beta-1 and beta-2 adrenergic antagonist used for migraine prophylaxis, tremor, and hypertension.',
        'common_uses': ['Migraine Prophylaxis', 'Essential Tremor', 'Performance Anxiety', 'Hypertension']
    },
    {
        'id': 'hydrochlorothiazide',
        'name': 'Hydrochlorothiazide (HCTZ)',
        'brand': 'Microzide',
        'class': 'Thiazide Diuretic',
        'description': 'Diuretic inhibiting sodium reabsorption in the distal convoluted tubule.',
        'common_uses': ['Hypertension', 'Peripheral Edema']
    },
    {
        'id': 'spironolactone',
        'name': 'Spironolactone',
        'brand': 'Aldactone',
        'class': 'Aldosterone Antagonist / Potassium-Sparing Diuretic',
        'description': 'Potassium-sparing diuretic used in heart failure, refractory hypertension, and hyperaldosteronism.',
        'common_uses': ['Heart Failure', 'Resistant Hypertension', 'Cirrhotic Ascites']
    },
    {
        'id': 'atorvastatin',
        'name': 'Atorvastatin',
        'brand': 'Lipitor',
        'class': 'HMG-CoA Reductase Inhibitor (Statin)',
        'description': 'Lipid-lowering agent reducing hepatic cholesterol synthesis and cardiovascular event risk.',
        'common_uses': ['Hypercholesterolemia', 'Cardiovascular Risk Reduction']
    },

    # Respiratory & ENT
    {
        'id': 'albuterol',
        'name': 'Albuterol / Salbutamol',
        'brand': 'Ventolin, ProAir',
        'class': 'Short-Acting Beta-2 Agonist (SABA)',
        'description': 'Inhaled bronchodilator for rapid relief of acute bronchospasm.',
        'common_uses': ['Asthma Acute Attack', 'COPD Bronchospasm', 'Exercise-Induced Bronchospasm']
    },
    {
        'id': 'fluticasone',
        'name': 'Fluticasone',
        'brand': 'Flonase, Flovent',
        'class': 'Corticosteroid (Inhaled / Nasal)',
        'description': 'Potent anti-inflammatory glucocorticoid for allergic rhinitis and chronic asthma maintenance.',
        'common_uses': ['Allergic Rhinitis', 'Chronic Asthma Prophylaxis']
    },
    {
        'id': 'pseudoephedrine',
        'name': 'Pseudoephedrine',
        'brand': 'Sudafed',
        'class': 'Sympathomimetic Decongestant',
        'description': 'Oral alpha/beta agonist promoting nasal mucosal vasoconstriction and airway clearance.',
        'common_uses': ['Nasal Congestion', 'Sinus Pressure']
    },
    {
        'id': 'diphenhydramine',
        'name': 'Diphenhydramine',
        'brand': 'Benadryl',
        'class': 'First-Generation Antihistamine (H1)',
        'description': 'Sedating antihistamine with anticholinergic properties used for acute allergic reactions and insomnia.',
        'common_uses': ['Allergic Reactions', 'Urticaria', 'Motion Sickness', 'Insomnia']
    },

    # Gastrointestinal
    {
        'id': 'omeprazole',
        'name': 'Omeprazole',
        'brand': 'Prilosec',
        'class': 'Proton Pump Inhibitor (PPI)',
        'description': 'Irreversible inhibitor of the gastric H+/K+ ATPase pump suppressing gastric acid production.',
        'common_uses': ['GERD', 'Peptic Ulcer Disease', 'Gastritis', 'Barrett Esophagus']
    },
    {
        'id': 'famotidine',
        'name': 'Famotidine',
        'brand': 'Pepcid',
        'class': 'Histamine H2-Receptor Antagonist',
        'description': 'Competitive H2 blocker reducing nocturnal and basal gastric acid secretion.',
        'common_uses': ['Acid Reflux', 'Heartburn', 'Dyspepsia']
    },
    {
        'id': 'ondansetron',
        'name': 'Ondansetron',
        'brand': 'Zofran',
        'class': '5-HT3 Receptor Antagonist',
        'description': 'Selective serotonin 5-HT3 blocker suppressing chemotherapy-induced or acute gastroenteritis nausea.',
        'common_uses': ['Nausea and Vomiting', 'Gastroenteritis Emesis']
    },

    # Antidiabetics & Endocrine
    {
        'id': 'metformin',
        'name': 'Metformin',
        'brand': 'Glucophage',
        'class': 'Biguanide Antidiabetic',
        'description': 'First-line oral antidiabetic reducing hepatic gluconeogenesis and enhancing insulin sensitivity.',
        'common_uses': ['Type 2 Diabetes Mellitus', 'Prediabetes']
    },
    {
        'id': 'prednisone',
        'name': 'Prednisone',
        'brand': 'Deltasone',
        'class': 'Systemic Glucocorticoid',
        'description': 'Broad-spectrum oral immunosuppressive and anti-inflammatory steroid.',
        'common_uses': ['Autoimmune Flare', 'Severe Asthma Exacerbation', 'Inflammatory Conditions']
    },

    # Neurological
    {
        'id': 'sumatriptan',
        'name': 'Sumatriptan',
        'brand': 'Imitrex',
        'class': 'Selective 5-HT1B/1D Agonist (Triptan)',
        'description': 'Cranial vasoconstrictor indicated for acute abortive therapy of migraine with or without aura.',
        'common_uses': ['Acute Migraine Attack', 'Cluster Headache']
    },
    {
        'id': 'sertraline',
        'name': 'Sertraline',
        'brand': 'Zoloft',
        'class': 'Selective Serotonin Reuptake Inhibitor (SSRI)',
        'description': 'Antidepressant elevating synaptic serotonin availability for mood and anxiety disorders.',
        'common_uses': ['Major Depressive Disorder', 'Panic Disorder', 'Generalized Anxiety']
    },

    # Antimicrobials
    {
        'id': 'amoxicillin',
        'name': 'Amoxicillin / Clavulanate',
        'brand': 'Augmentin',
        'class': 'Beta-Lactam Antibiotic with Beta-Lactamase Inhibitor',
        'description': 'Broad-spectrum bactericidal penicillin derivative for respiratory, ENT, and cutaneous infections.',
        'common_uses': ['Bacterial Sinusitis', 'Otitis Media', 'Community-Acquired Pneumonia']
    },
    {
        'id': 'ciprofloxacin',
        'name': 'Ciprofloxacin',
        'brand': 'Cipro',
        'class': 'Fluoroquinolone Antibiotic',
        'description': 'DNA gyrase inhibitor indicated for complicated urinary tract infections and bacterial gastroenteritis.',
        'common_uses': ['Urinary Tract Infections', 'Pyelonephritis', 'Bacterial Diarrhea']
    },
    {
        'id': 'doxycycline',
        'name': 'Doxycycline',
        'brand': 'Vibramycin',
        'class': 'Tetracycline Antibiotic',
        'description': 'Protein synthesis inhibitor for atypical pneumonia, tick-borne illnesses, and acne vulgaris.',
        'common_uses': ['Atypical Pneumonia', 'Lyme Disease', 'Acne']
    },
    {
        'id': 'metronidazole',
        'name': 'Metronidazole',
        'brand': 'Flagyl',
        'class': 'Nitroimidazole Antimicrobial',
        'description': 'Antiprotozoal and anaerobic antibacterial agent used in intra-abdominal and pelvic infections.',
        'common_uses': ['Anaerobic Infections', 'Giardiasis', 'Bacterial Vaginosis', 'C. difficile']
    }
]


# Clinical Disease-to-Drug Contraindication & Caution Catalog
CONTRAINDICATION_RULES = [
    # GASTROINTESTINAL & ULCERATIVE DISEASES
    {
        'disease_keywords': ['gerd', 'reflux', 'gastritis', 'peptic ulcer', 'ulcer', 'colitis', 'diverticul', 'gastrointestinal hemorrhage', 'esophagitis', 'stomach'],
        'contraindicated_drugs': ['ibuprofen', 'naproxen', 'aspirin', 'ketorolac'],
        'severity': 'CONTRAINDICATED',
        'title': 'Severe Gastric Mucosal Injury & Hemorrhage Hazard',
        'mechanism': 'Non-selective COX-1/COX-2 inhibition blocks protective gastric prostaglandin synthesis (PGE2, PGI2), compromising the mucosal bicarbonate barrier and exponentially increasing the risk of acute mucosal ulceration, upper GI perforation, and life-threatening bleeding.',
        'safe_alternatives': 'Acetaminophen (Tylenol) up to 2g/day for mild-to-moderate analgesia, or topical analgesics (e.g., Voltaren gel) under clinical supervision.',
        'clinical_action': 'Immediately avoid all systemic NSAIDs and non-buffered salicylates. Use acid-suppressive therapy (PPI / H2 blocker) if gastroprotection is required.'
    },
    {
        'disease_keywords': ['gerd', 'reflux', 'heartburn', 'esophagitis'],
        'contraindicated_drugs': ['alendronate', 'aspirin', 'iron supplements', 'potassium supplements'],
        'severity': 'CAUTION',
        'title': 'Direct Chemical Esophagitis Risk',
        'mechanism': 'Oral irritants can cause localized caustic injury to the lower esophageal sphincter and esophageal mucosa, triggering painful pill-induced esophagitis.',
        'safe_alternatives': 'Liquid or well-buffered formulations; take standing with full glass of water and remain upright for 30 minutes.',
        'clinical_action': 'Monitor for worsening dysphagia or odynophagia.'
    },

    # RESPIRATORY DISEASES (ASTHMA / COPD)
    {
        'disease_keywords': ['asthma', 'bronch', 'copd', 'respiratory failure', 'emphysema'],
        'contraindicated_drugs': ['propranolol'],
        'severity': 'CONTRAINDICATED',
        'title': 'Fatal Acute Bronchospasm Induced by Beta-2 Blockade',
        'mechanism': 'Non-selective beta adrenergic antagonists block pulmonary beta-2 receptors, leading to unopposed parasympathetic vagal tone and profound, potentially refractory bronchoconstriction and respiratory failure in hyperreactive airways.',
        'safe_alternatives': 'Cardioselective beta-1 blockers (e.g., low-dose Metoprolol with monitoring) if beta-blockade is compulsory, or Calcium Channel Blockers (Amlodipine) for hypertension.',
        'clinical_action': 'Strictly avoid non-selective beta-blockers. Keep rescue short-acting beta-agonist (Albuterol) accessible.'
    },
    {
        'disease_keywords': ['asthma', 'nasal polyp', 'sinusitis'],
        'contraindicated_drugs': ['aspirin', 'ibuprofen', 'naproxen', 'ketorolac'],
        'severity': 'CAUTION',
        'title': 'Aspirin-Exacerbated Respiratory Disease (AERD / Samter Triad)',
        'mechanism': 'In susceptible patients with asthma and chronic rhinosinusitis, COX-1 inhibition shunts arachidonic acid metabolism down the 5-lipoxygenase pathway, inducing catastrophic leukotriene overproduction and acute severe bronchospasm.',
        'safe_alternatives': 'Acetaminophen / Paracetamol (doses <= 1000mg usually tolerated); Selective COX-2 inhibitors with prior challenge testing.',
        'clinical_action': 'Assess patient for personal history of adverse respiratory reactions to aspirin or NSAIDs.'
    },

    # CARDIOVASCULAR & HYPERTENSIVE CONDITIONS
    {
        'disease_keywords': ['hypertension', 'coronary', 'heart disease', 'angina', 'infarction', 'heart failure', 'arrhythmia'],
        'contraindicated_drugs': ['pseudoephedrine'],
        'severity': 'CONTRAINDICATED',
        'title': 'Severe Sympathomimetic Vasoconstriction & Arrhythmia Hazard',
        'mechanism': 'Direct and indirect peripheral alpha-1 and beta-1 adrenergic stimulation elevates systemic vascular resistance, precipitating hypertensive urgency, elevated myocardial oxygen demand, or dangerous ventricular dysrhythmias.',
        'safe_alternatives': 'Saline nasal irrigation, intranasal fluticasone corticosteroids, or second-generation non-stimulant antihistamines (Cetirizine).',
        'clinical_action': 'Avoid oral sympathomimetic decongestants. Instruct patient to check blood pressure if inadvertently exposed.'
    },
    {
        'disease_keywords': ['hypertension', 'heart failure'],
        'contraindicated_drugs': ['ibuprofen', 'naproxen'],
        'severity': 'CAUTION',
        'title': 'Fluid Retention & Blunting of Antihypertensive Efficacy',
        'mechanism': 'Renal prostaglandin inhibition promotes sodium and water retention and attenuates the vasodilatory action of ACE inhibitors, ARBs, and diuretics, destabilizing blood pressure control.',
        'safe_alternatives': 'Acetaminophen for pain management; ensure optimal dietary sodium restriction.',
        'clinical_action': 'Monitor serial blood pressure and check for dependent pedal edema.'
    },
    {
        'disease_keywords': ['angina', 'coronary artery disease', 'myocardial infarction', 'stroke'],
        'contraindicated_drugs': ['sumatriptan'],
        'severity': 'CONTRAINDICATED',
        'title': 'Coronary Artery Vasospasm & Acute Ischemic Hazard',
        'mechanism': '5-HT1B/1D receptor activation triggers coronary arterial constriction, which may precipitate acute myocardial ischemia, Prinzmetal angina, or infarction in patients with underlying vascular disease.',
        'safe_alternatives': 'Non-vasoconstrictive abortive migraine therapies such as CGRP antagonists (e.g., Rimegepant) or antiemetics with acetaminophen.',
        'clinical_action': 'Contraindicated in established ischemic heart disease or uncontrolled hypertension.'
    },

    # RENAL / KIDNEY CONDITIONS
    {
        'disease_keywords': ['kidney disease', 'renal', 'nephr', 'glomerul', 'renal failure', 'cystitis'],
        'contraindicated_drugs': ['ibuprofen', 'naproxen', 'ketorolac'],
        'severity': 'CONTRAINDICATED',
        'title': 'Acute Tubular & Hemodynamic Renal Injury',
        'mechanism': 'Inhibition of vasodilatory renal prostaglandins causes afferent arteriolar vasoconstriction, sharply reducing glomerular filtration rate (GFR) and accelerating progression of acute or chronic kidney disease.',
        'safe_alternatives': 'Acetaminophen (with appropriate renal interval adjustments) or non-pharmacological modalities.',
        'clinical_action': 'Check baseline Serum Creatinine, Blood Urea Nitrogen (BUN), and eGFR before prescribing analgesics.'
    },

    # HEPATIC & LIVER CONDITIONS
    {
        'disease_keywords': ['hepatitis', 'liver', 'cirrhosis', 'jaundice', 'hepatic'],
        'contraindicated_drugs': ['acetaminophen'],
        'severity': 'CAUTION',
        'title': 'Hepatotoxicity Risk & Glutathione Depletion',
        'mechanism': 'Impaired hepatic CYP450 metabolism and depleted hepatic glutathione reserves increase susceptibility to toxic accumulation of the electrophilic metabolite N-acetyl-p-benzoquinone imine (NAPQI), risking centrilobular necrosis.',
        'safe_alternatives': 'Low-dose Acetaminophen (strictly limited to maximum 1.5g to 2.0g per 24 hours under medical supervision).',
        'clinical_action': 'Do not exceed 2g/day. Closely track AST, ALT, Total Bilirubin, and INR.'
    },

    # METABOLIC & ENDOCRINE CONDITIONS
    {
        'disease_keywords': ['diabetes', 'hyperglycemia', 'metabolic'],
        'contraindicated_drugs': ['prednisone'],
        'severity': 'CAUTION',
        'title': 'Severe Glucocorticoid-Induced Hyperglycemia',
        'mechanism': 'Systemic glucocorticoids enhance hepatic gluconeogenesis, inhibit peripheral glucose uptake in skeletal muscle, and induce marked peripheral insulin resistance, driving acute hyperglycemic crises.',
        'safe_alternatives': 'Targeted topical/inhaled formulations when possible; intensify blood glucose monitoring and adjust insulin/hypoglycemic doses.',
        'clinical_action': 'Increase self-monitoring of blood glucose (SMBG) frequency during corticosteroid therapy.'
    },
    {
        'disease_keywords': ['diabetes'],
        'contraindicated_drugs': ['propranolol'],
        'severity': 'CAUTION',
        'title': 'Masking of Sympathetic Hypoglycemic Warning Signs',
        'mechanism': 'Beta-adrenergic blockade blunts the autonomic warning signs of acute hypoglycemia (tremor, palpitations, tachycardia), leaving only diaphoresis, which significantly delays patient recognition and treatment.',
        'safe_alternatives': 'Cardioselective beta-1 blockers (e.g., Metoprolol) if beta blockade is mandatory.',
        'clinical_action': 'Educate patient to recognize sweating as the primary indicator of hypoglycemia.'
    },

    # GOUT & HYPERURICEMIA
    {
        'disease_keywords': ['gout', 'hyperuricemia', 'joint pain'],
        'contraindicated_drugs': ['aspirin', 'hydrochlorothiazide'],
        'severity': 'CAUTION',
        'title': 'Renal Urate Retention & Acute Gout Flare Precipitation',
        'mechanism': 'Low-dose salicylates and thiazide diuretics compete with uric acid for renal tubular organic acid transport, decreasing urinary urate clearance and precipitating acute monoarticular flares.',
        'safe_alternatives': 'Naproxen or Colchicine for acute attacks; Losartan (possesses intrinsic uricosuric properties) as an antihypertensive choice.',
        'clinical_action': 'Monitor serum uric acid levels and avoid sub-therapeutic aspirin doses for analgesia.'
    }
]


# Clinically Significant Food, Beverage & Dietary Interactions
DIETARY_INTERACTIONS = [
    {
        'drug_ids': ['atorvastatin', 'amlodipine'],
        'dietary_item': 'Grapefruit & Grapefruit Juice',
        'mechanism': 'Potent intestinal CYP3A4 enzyme inhibition increases systemic bioavailability of the drug by up to 200–300%, markedly increasing the risk of rhabdomyolysis or profound hypotension.',
        'action': 'Avoid consumption of fresh grapefruit or grapefruit juice while taking this medication.'
    },
    {
        'drug_ids': ['lisinopril', 'losartan', 'spironolactone'],
        'dietary_item': 'High-Potassium Foods & Salt Substitutes',
        'mechanism': 'Additive potassium-retention by renin-angiotensin-aldosterone blockade increases the risk of life-threatening cardiac arrhythmias secondary to severe hyperkalemia.',
        'action': 'Moderate intake of potassium-dense foods (bananas, potatoes, coconut water) and avoid potassium chloride-based salt substitutes.'
    },
    {
        'drug_ids': ['doxycycline', 'ciprofloxacin'],
        'dietary_item': 'Dairy Products & Calcium / Iron Supplements',
        'mechanism': 'Polyvalent cations (Ca2+, Mg2+, Fe2+, Al3+) form insoluble chemical chelates with the antibiotic molecules in the gastrointestinal lumen, preventing systemic absorption and causing clinical treatment failure.',
        'action': 'Administer medication at least 2 hours before or 4 hours after consuming dairy, antacids, or mineral supplements.'
    },
    {
        'drug_ids': ['metronidazole'],
        'dietary_item': 'Alcohol & Alcoholic Beverages',
        'mechanism': 'Inhibition of hepatic aldehyde dehydrogenase causes toxic accumulation of acetaldehyde, triggering a severe disulfiram-like reaction (violent flushing, palpitations, chest tightness, nausea, and vomiting).',
        'action': 'Completely abstain from alcohol during treatment and for at least 48 to 72 hours after the final dose.'
    },
    {
        'drug_ids': ['diphenhydramine', 'tramadol', 'alprazolam', 'sertraline'],
        'dietary_item': 'Alcohol & Central Depressants',
        'mechanism': 'Synergistic central nervous system (CNS) and respiratory depression can result in profound sedation, cognitive impairment, motor incoordination, and respiratory arrest.',
        'action': 'Do not consume alcoholic beverages while taking central-acting sedatives or analgesics.'
    }
]


def evaluate_medication_safety(disease_name, selected_med_ids, current_symptoms=None):
    """
    Evaluates patient medications against the diagnosed/suspected condition.
    Returns:
      - overall_status: 'HIGH_RISK' | 'CAUTION' | 'SAFE'
      - flagged_contraindications: list of detected condition-drug warnings
      - flagged_dietary_warnings: list of detected food/drug interactions
      - safe_medications: list of medications with no severe flags
      - executive_summary: clinical guidance summary
      - total_checked: count of medications evaluated
    """
    disease_lower = (disease_name or '').lower().strip()
    selected_med_ids = [str(m).lower().strip() for m in (selected_med_ids or [])]

    # Map ID to med object
    catalog_map = {m['id']: m for m in MEDICATION_CATALOG}
    
    flagged_contraindications = []
    flagged_dietary_warnings = []
    has_contraindication = False
    has_caution = False

    # Check each drug against contraindication rules for the given disease
    for rule in CONTRAINDICATION_RULES:
        # Check if rule matches the disease
        matches_disease = any(kw in disease_lower for kw in rule['disease_keywords'])
        if not matches_disease:
            continue

        # Check which of the user's medications trigger this rule
        for med_id in selected_med_ids:
            if med_id in rule['contraindicated_drugs']:
                med_obj = catalog_map.get(med_id, {'name': med_id.title(), 'brand': ''})
                flagged_contraindications.append({
                    'med_id': med_id,
                    'med_name': med_obj['name'],
                    'med_brand': med_obj.get('brand', ''),
                    'severity': rule['severity'],
                    'title': rule['title'],
                    'mechanism': rule['mechanism'],
                    'safe_alternatives': rule['safe_alternatives'],
                    'clinical_action': rule['clinical_action']
                })
                if rule['severity'] == 'CONTRAINDICATED':
                    has_contraindication = True
                else:
                    has_caution = True

    # Check Dietary Interactions
    for d_rule in DIETARY_INTERACTIONS:
        intersecting_drugs = [med_id for med_id in selected_med_ids if med_id in d_rule['drug_ids']]
        if intersecting_drugs:
            drug_names = [catalog_map.get(did, {}).get('name', did.title()) for did in intersecting_drugs]
            flagged_dietary_warnings.append({
                'dietary_item': d_rule['dietary_item'],
                'drug_names': drug_names,
                'mechanism': d_rule['mechanism'],
                'action': d_rule['action']
            })

    # Identify safe medications
    flagged_ids = {f['med_id'] for f in flagged_contraindications}
    safe_medications = [
        catalog_map[m] for m in selected_med_ids
        if m in catalog_map and m not in flagged_ids
    ]

    # Compute overall status
    if has_contraindication:
        overall_status = 'HIGH_RISK'
        summary = (
            f"CRITICAL SAFETY WARNING: High-risk pharmacological contraindications detected for **{disease_name}**. "
            f"One or more of your active medications may cause adverse clinical exacerbations or mucosal/vascular injury. "
            f"Review flagged medications with your physician immediately."
        )
    elif has_caution:
        overall_status = 'CAUTION'
        summary = (
            f"CLINICAL CAUTION ADVISED: Potential drug-condition interactions identified with **{disease_name}**. "
            f"Close monitoring of vital signs, blood chemistry, or dosage titration is recommended."
        )
    else:
        overall_status = 'SAFE'
        summary = (
            f"No direct contraindications detected between your selected medications and **{disease_name}**. "
            f"Always follow your healthcare provider's prescribed dosing regimen."
        )

    return {
        'disease_name': disease_name,
        'overall_status': overall_status,
        'flagged_contraindications': flagged_contraindications,
        'flagged_dietary_warnings': flagged_dietary_warnings,
        'safe_medications': safe_medications,
        'executive_summary': summary,
        'total_checked': len(selected_med_ids),
        'flagged_count': len(flagged_contraindications)
    }
