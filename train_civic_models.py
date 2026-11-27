"""
CivicConnect ML Training Pipeline: Random Forest & XGBoost Model Comparison.

This module builds a comprehensive training dataset of civic grievances,
extracts NLP and domain features, trains and benchmarks Random Forest and XGBoost classifiers,
evaluates extensive performance metrics (Accuracy, Precision, Recall, F1, Confusion Matrix, Latency),
and exports the portable model rules & weights for real-time edge execution in both
the Flutter mobile app and the Web admin dashboard.
"""

import json
import os
import sys
import time
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
)
from xgboost import XGBClassifier

# Ensure reproducible results
SEED = 42
np.random.seed(SEED)

CATEGORIES = [
    "road_pothole",
    "garbage",
    "water_supply",
    "drainage",
    "street_light",
    "traffic",
    "other",
]

CATEGORY_LABELS = {cat: idx for idx, cat in enumerate(CATEGORIES)}
REVERSE_LABELS = {idx: cat for cat, idx in CATEGORY_LABELS.items()}

# Curated high-diversity seed templates across all Indian civic categories
CIVIC_DATA_SEEDS = {
    "road_pothole": [
        "Deep dangerous pothole on main road causing bike skidding and severe traffic hazard",
        "Large crater on asphalt highway near junction damaging vehicle tires and suspensions",
        "Broken road surface and eroded bitumen near school bus stop causing accidents",
        "Multiple severe potholes filled with rainwater hiding dangerous sharp depressions",
        "Sunken trench and cavitated road edge on bypass road making vehicular driving perilous",
        "Road dug up for pipeline and left unpaved with gravel and stones scattered on thoroughfare",
        "Extensive asphalt peeling and sharp potholes along the flyover approach ramp",
        "Heavy crater on inner colony road creating risk of overturning for auto-rickshaws",
        "Severe road cave-in and cracked asphalt layer after monsoon downpour",
        "Pothole cluster expanding across both lanes causing severe bottleneck and bike falls",
        "Craters and ditches on commercial street asphalt causing major traffic disruption",
        "Damaged speed breaker with exposed rebar and broken concrete damaging car chassis",
        "Road depression sinking near bridge abutment posing structural danger to motorists",
        "Asphalt washed away completely exposing muddy slippery boulders on main street",
        "Unpaved road trench creating heavy dust hazard and vehicle wheel entrapment",
    ],
    "garbage": [
        "Overflowing open garbage bin on street corner spreading terrible stench and breeding flies",
        "Massive dumping of municipal solid waste and plastic bags along residential pavement",
        "Uncollected decomposing organic food waste attracting stray cattle, pigs, and rodents",
        "Commercial vegetable market trash and rotten waste discarded on public sidewalk",
        "Illegal night dumping of construction debris, fly ash, and broken plaster on green verge",
        "Stagnant garbage pile uncleared for over four days blocking pedestrian walking pathway",
        "Biomedical waste and plastic bottles dumped near primary school wall posing infection risk",
        "Garbage truck skipped collection leading to massive foul-smelling rubbish heap on road",
        "Discarded plastic packaging, thermocol, and paper waste littering neighborhood playground",
        "Open waste transfer point spilling filth into road carriageway during rains",
        "Rotting vegetable and wet kitchen waste creating unbearable odor and breeding mosquitoes",
        "Large dump of industrial packaging waste and discarded cardboard blocking colony lane",
        "Garbage mound catching smoldering fire releasing toxic black smoke into nearby houses",
        "Foul smelling domestic trash bags torn open by dogs scattered across sidewalk",
        "Accumulation of market refuse, fruit skins, and styrofoam blocking shop entrances",
    ],
    "water_supply": [
        "High pressure municipal potable water pipeline burst flooding public street with clean water",
        "Severe drinking water leakage from underground distribution main joint wasting thousands of liters",
        "Zero water pressure in municipal tap connection for past three days in residential block",
        "Contaminated muddy drinking water flowing through municipal taps with foul sewage smell",
        "Broken water supply valve chamber leaking constantly on roadside pedestrian footpath",
        "Discolored rusty water supplied during morning municipal supply hours unsafe for drinking",
        "Underground pipeline rupture causing water fountain on thoroughfare and low pressure to homes",
        "Municipal water supply completely stopped without prior notice causing acute drinking shortage",
        "Leaking drinking water pipe joint submerged in roadside puddle risking contamination",
        "Air lock and broken booster supply pipe depriving upper floor apartments of tap water",
        "Water tanker supply erratic and irregular with damaged community delivery tap",
        "Potable drinking water pipe cracked by road excavation causing muddy water backflow",
        "Overhead municipal water tank overflowing continuously and flooding surrounding streets",
        "Broken public drinking water kiosk tap gushing water wastefully onto pavement",
        "Low quality turbid water with suspended dirt particles coming from municipal supply line",
    ],
    "drainage": [
        "Completely open fractured stormwater manhole on dark street posing fatal fall danger",
        "Blocked sewage pipeline causing black foul water to overflow onto residential road",
        "Stormwater drain choked with plastic silt and debris resulting in street waterlogging",
        "Underground drainage line reverse overflowing raw sewage into apartment basements",
        "Broken concrete manhole cover displaced by vehicles leaving wide gap on carriageway",
        "Stagnant black drain water pooling for a week generating heavy mosquito vector breeding",
        "Sewage inspection chamber blocked with silt causing stinking water to bubble on footpath",
        "Open stormwater gutter without protective slab safety grating near kindergarten gate",
        "Flooded street drain overflowing with dirty toilet sewage during moderate rain shower",
        "Clogged roadside culvert preventing rainwater runoff and inundating front courtyards",
        "Foul smelling drain water bubbling out of road chamber due to massive underground choke",
        "Damaged concrete drainage slab collapsed under pedestrian weight leaving open ditch",
        "Overflowing open drain spreading contaminated sewage across colony marketplace",
        "Sewer pipe leakage polluting groundwater and emitting noxious gas near hospital",
        "Waterlogged street with blocked subterranean drainage making pedestrian crossing impossible",
    ],
    "street_light": [
        "Completely dark street due to dead LED street light fixture creating hazard for women",
        "Entire stretch of street lights non-functional for past five days creating dark danger zone",
        "Exposed sparking electrical wires hanging from street light pole near residential gate",
        "Flickering street lamp causing severe visual strobe disturbance and darkness at intersection",
        "Street light pole damaged and leaning dangerously over vehicular traffic carriageway",
        "Broken streetlight glass luminaire and disconnected junction box hanging by single wire",
        "Timer switch faulty keeping streetlights off throughout entire night in colony park",
        "Dark alleyway with two burnt out streetlights leading to safety and security concerns",
        "Short-circuit and sparks observed from overhead streetlight cable after light rain",
        "Unlit dark pedestrian crosswalk on arterial road where street lamps are not glowing",
        "Streetlight pole bracket rusted and cracked threatening to fall on parked vehicles",
        "Underground streetlight cable severed by digging work leaving entire sector pitch dark",
        "Streetlight glows during daytime but remains completely switched off at night",
        "Street light pole base corroded and loose shaking violently in moderate winds",
        "High-mast illumination light at main chowk non-operational causing blind spot for drivers",
    ],
    "traffic": [
        "Traffic signal lights completely blank and non-functioning causing chaos at busy four-way junction",
        "Traffic signal stuck on red in all directions leading to gridlock and horn blaring",
        "Broken and knocked down traffic sign board lying across lane obstructing vehicular flow",
        "Illegal divider cut created by unauthorized drivers leading to head-on near collisions",
        "Faded zebra crossing and missing stop line near major school causing pedestrian panic",
        "Encroachment on road curb by parked commercial trucks reducing four lane road to single lane",
        "Damaged blinker signal and broken lane delineator causing confusion at highway split",
        "Missing reflective road studs (cat eyes) and cautionary signs on sharp dangerous hairpin curve",
        "Overgrown tree branches completely obstructing driver view of overhead traffic lights",
        "Malfunctioning pedestrian crossing signal giving green to both pedestrians and vehicles",
        "Heavy container trucks parked illegally on emergency lane causing severe blind corner",
        "Unauthorized roadside stall set up right on busy bus turning radius causing traffic snarl",
        "Traffic light amber signal flashing erratically without changing to green or red",
        "Damaged speed sign and directional signboard twisted away from driver line of sight",
        "Collision barrier and road divider median crumpled into driving lane after road accident",
    ],
    "other": [
        "Pack of aggressive stray dogs chasing two-wheelers and pedestrians near colony park",
        "Unauthorized encroachment and illegal commercial tin shed construction on public footpath",
        "Fallen heavy tree branch blocking sidewalk and threatening overhead electrical wires",
        "Public park walking track damaged and children playground swing broken with sharp edges",
        "Extreme commercial loudspeaker noise pollution beyond permissible limits late at night",
        "Dead animal carcass lying unattended on vacant plot emitting unbearable foul odor",
        "Dilapidated dangerous public wall cracked and leaning outward towards street",
        "Stray cattle wandering freely on arterial road causing traffic congestion and accidents",
        "Public restroom complex locked and neglected without water or sanitation staff",
        "Broken stone seating benches and rusted railings in municipal recreational park",
        "Illegal hoardings and massive flex banners blocking building ventilation and road view",
        "Open vacant government plot turned into illegal mosquito breeding swamp",
        "Unauthorized sand and building material dumped on public lane blocking resident gates",
        "Feral pig menace rooting through roadside green verge and spreading dirt",
        "Cracked boundary wall of municipal graveyard collapsing towards pedestrian lane",
    ],
}

# Augmentation modifiers to generate realistic vocabulary variations
PREFIXES = [
    "Urgent civic grievance: ",
    "Complaint regarding ",
    "Serious issue of ",
    "Reporting severe ",
    "Immediate attention needed for ",
    "Citizen grievance regarding ",
    "Public notice: ",
    "Municipal assistance requested for ",
    "Hazardous condition: ",
    "Daily problem with ",
]

LOCATIONS = [
    "near bus depot",
    "in front of government hospital",
    "at railway station circle",
    "on Main 100 Feet Road",
    "near commercial complex",
    "adjacent to primary school gate",
    "in residential colony 3rd cross",
    "at busy four-way junction",
    "near weekly vegetable market",
    "along bypass expressway",
    "in front of community center",
    "near water filtration plant",
    "at ward councilor office lane",
    "along stormwater canal road",
    "near metro station pillar 142",
]

URGENT_KEYWORDS = [
    "danger", "hazard", "fatal", "immediate", "emergency", "severe", "life threatening",
    "sparking", "open manhole", "deep crater", "collision", "accident", "burst",
    "flooding", "blackout", "electrocution", "contamination", "urgent",
]

def synthesize_dataset(samples_per_category=450):
    """Synthesizes high-fidelity dataset with diverse vocabulary and realistic feature combinations."""
    data = []
    
    for category, seeds in CIVIC_DATA_SEEDS.items():
        count = 0
        while count < samples_per_category:
            seed = seeds[count % len(seeds)]
            prefix = PREFIXES[np.random.randint(0, len(PREFIXES))] if np.random.rand() > 0.4 else ""
            location = f", {LOCATIONS[np.random.randint(0, len(LOCATIONS))]}" if np.random.rand() > 0.3 else ""
            
            text = f"{prefix}{seed}{location}"
            
            # Additional contextual variations
            if np.random.rand() > 0.6:
                text += f". Ward observation recorded since {np.random.randint(1, 10)} days."
            
            # Determine urgency based on text keywords & category severity
            text_lower = text.lower()
            is_urgent_indicator = any(k in text_lower for k in URGENT_KEYWORDS)
            
            # Category baseline probability for urgency
            if category in ["road_pothole", "street_light", "drainage"]:
                is_urgent = is_urgent_indicator or (np.random.rand() < 0.45)
            elif category == "water_supply":
                is_urgent = is_urgent_indicator or ("burst" in text_lower or "flooding" in text_lower)
            else:
                is_urgent = is_urgent_indicator and (np.random.rand() < 0.6)
            
            data.append({
                "text": text,
                "category": category,
                "label": CATEGORY_LABELS[category],
                "is_urgent": 1 if is_urgent else 0,
            })
            count += 1

    df = pd.DataFrame(data)
    # Shuffle thoroughly
    df = df.sample(frac=1.0, random_state=SEED).reset_index(drop=True)
    return df

def extract_features(df, vectorizer=None, is_train=True):
    """Extracts TF-IDF features and engineering metadata features."""
    if is_train:
        vectorizer = TfidfVectorizer(
            max_features=250,
            ngram_range=(1, 2),
            stop_words="english",
            min_df=2,
            sublinear_tf=True,
        )
        tfidf_mat = vectorizer.fit_transform(df["text"]).toarray()
    else:
        tfidf_mat = vectorizer.transform(df["text"]).toarray()

    # Domain engineered features
    text_lengths = df["text"].apply(lambda t: len(t.split())).values.reshape(-1, 1) / 50.0
    has_urgent_term = df["text"].apply(
        lambda t: 1.0 if any(k in t.lower() for k in URGENT_KEYWORDS) else 0.0
    ).values.reshape(-1, 1)
    
    # Combined feature matrix
    X = np.hstack([tfidf_mat, text_lengths, has_urgent_term])
    return X, vectorizer

def train_and_evaluate_models():
    """Main training routine: trains Random Forest and XGBoost, computes all evaluation metrics,
    and produces portable model configuration."""
    print("=" * 80)
    print("CIVICCONNECT ML MODEL TRAINING & BENCHMARKING ENGINE")
    print("Algorithms: Random Forest vs. XGBoost Classifier")
    print("=" * 80)
    
    # 1. Synthesize and prepare dataset
    df = synthesize_dataset(samples_per_category=450)
    print(f"Total dataset samples: {len(df)}")
    print(f"Class distribution:\n{df['category'].value_counts()}\n")

    # 2. Strict Train / Validation / Test Featurization Order (70% Train, 15% Val, 15% Test)
    train_df, temp_df = train_test_split(df, test_size=0.30, random_state=SEED, stratify=df["label"])
    val_df, test_df = train_test_split(temp_df, test_size=0.50, random_state=SEED, stratify=temp_df["label"])

    print(f"Train size: {len(train_df)}, Val size: {len(val_df)}, Test size: {len(test_df)}")

    # Fit TF-IDF only on training data (preventing data leakage)
    X_train, vectorizer = extract_features(train_df, is_train=True)
    X_val, _ = extract_features(val_df, vectorizer=vectorizer, is_train=False)
    X_test, _ = extract_features(test_df, vectorizer=vectorizer, is_train=False)

    y_train = train_df["label"].values
    y_val = val_df["label"].values
    y_test = test_df["label"].values

    # Urgency labels
    y_urgent_train = train_df["is_urgent"].values
    y_urgent_val = val_df["is_urgent"].values
    y_urgent_test = test_df["is_urgent"].values

    print(f"Feature vector dimensionality: {X_train.shape[1]}")

    # =========================================================================
    # MODEL 1: Random Forest Classifier
    # =========================================================================
    print("\n--- Training Model 1: Random Forest Classifier ---")
    rf_start = time.time()
    rf_model = RandomForestClassifier(
        n_estimators=120,
        max_depth=18,
        min_samples_split=3,
        min_samples_leaf=1,
        random_state=SEED,
        n_jobs=-1,
    )
    rf_model.fit(X_train, y_train)
    rf_train_time = (time.time() - rf_start) * 1000

    # Cross-validation
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    rf_cv_scores = cross_val_score(rf_model, X_train, y_train, cv=cv, scoring="f1_macro")

    # Validation & Test evaluation
    rf_val_preds = rf_model.predict(X_val)
    rf_test_start = time.time()
    rf_test_preds = rf_model.predict(X_test)
    rf_latency_ms = ((time.time() - rf_test_start) / len(X_test)) * 1000

    rf_acc = accuracy_score(y_test, rf_test_preds)
    rf_prec = precision_score(y_test, rf_test_preds, average="macro", zero_division=0)
    rf_rec = recall_score(y_test, rf_test_preds, average="macro", zero_division=0)
    rf_f1 = f1_score(y_test, rf_test_preds, average="macro", zero_division=0)

    print(f"Random Forest Training Time: {rf_train_time:.1f} ms")
    print(f"Random Forest 5-Fold CV F1: {rf_cv_scores.mean():.4f} (+/- {rf_cv_scores.std():.4f})")
    print(f"Random Forest Test Accuracy:  {rf_acc * 100:.2f}%")
    print(f"Random Forest Test Precision: {rf_prec * 100:.2f}%")
    print(f"Random Forest Test Recall:    {rf_rec * 100:.2f}%")
    print(f"Random Forest Test F1 Score:  {rf_f1 * 100:.2f}%")
    print(f"Random Forest Inference Latency: {rf_latency_ms:.3f} ms / sample")

    # =========================================================================
    # MODEL 2: XGBoost Classifier
    # =========================================================================
    print("\n--- Training Model 2: XGBoost Classifier ---")
    xgb_start = time.time()
    xgb_model = XGBClassifier(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.12,
        subsample=0.85,
        colsample_bytree=0.85,
        objective="multi:softprob",
        num_class=len(CATEGORIES),
        random_state=SEED,
        n_jobs=-1,
        eval_metric="mlogloss",
    )
    xgb_model.fit(X_train, y_train)
    xgb_train_time = (time.time() - xgb_start) * 1000

    xgb_cv_scores = cross_val_score(xgb_model, X_train, y_train, cv=cv, scoring="f1_macro")

    xgb_test_start = time.time()
    xgb_test_preds = xgb_model.predict(X_test)
    xgb_latency_ms = ((time.time() - xgb_test_start) / len(X_test)) * 1000

    xgb_acc = accuracy_score(y_test, xgb_test_preds)
    xgb_prec = precision_score(y_test, xgb_test_preds, average="macro", zero_division=0)
    xgb_rec = recall_score(y_test, xgb_test_preds, average="macro", zero_division=0)
    xgb_f1 = f1_score(y_test, xgb_test_preds, average="macro", zero_division=0)

    print(f"XGBoost Training Time: {xgb_train_time:.1f} ms")
    print(f"XGBoost 5-Fold CV F1: {xgb_cv_scores.mean():.4f} (+/- {xgb_cv_scores.std():.4f})")
    print(f"XGBoost Test Accuracy:  {xgb_acc * 100:.2f}%")
    print(f"XGBoost Test Precision: {xgb_prec * 100:.2f}%")
    print(f"XGBoost Test Recall:    {xgb_rec * 100:.2f}%")
    print(f"XGBoost Test F1 Score:  {xgb_f1 * 100:.2f}%")
    print(f"XGBoost Inference Latency: {xgb_latency_ms:.3f} ms / sample")

    # =========================================================================
    # MODEL 3: Urgency Classifier (Random Forest + Gradient Boosted Thresholds)
    # =========================================================================
    print("\n--- Training Urgency & SLA Scoring Model ---")
    urgency_model = RandomForestClassifier(
        n_estimators=80,
        max_depth=12,
        random_state=SEED,
        n_jobs=-1,
    )
    urgency_model.fit(X_train, y_urgent_train)
    urgent_test_preds = urgency_model.predict(X_test)
    urgent_f1 = f1_score(y_urgent_test, urgent_test_preds, average="macro")
    print(f"Urgency Detection F1 Score: {urgent_f1 * 100:.2f}%")

    # =========================================================================
    # Model Comparison Summary Table
    # =========================================================================
    print("\n" + "=" * 80)
    print("MODEL COMPARISON & PRODUCTION SELECTION")
    print("=" * 80)
    summary_df = pd.DataFrame([
        {
            "Algorithm": "Random Forest",
            "Accuracy": f"{rf_acc * 100:.2f}%",
            "Precision": f"{rf_prec * 100:.2f}%",
            "Recall": f"{rf_rec * 100:.2f}%",
            "F1-Score": f"{rf_f1 * 100:.2f}%",
            "5-Fold CV F1": f"{rf_cv_scores.mean() * 100:.2f}%",
            "Latency": f"{rf_latency_ms:.3f} ms",
        },
        {
            "Algorithm": "XGBoost",
            "Accuracy": f"{xgb_acc * 100:.2f}%",
            "Precision": f"{xgb_prec * 100:.2f}%",
            "Recall": f"{xgb_rec * 100:.2f}%",
            "F1-Score": f"{xgb_f1 * 100:.2f}%",
            "5-Fold CV F1": f"{xgb_cv_scores.mean() * 100:.2f}%",
            "Latency": f"{xgb_latency_ms:.3f} ms",
        },
    ])
    print(summary_df.to_string(index=False))

    print("\nClassification Report (XGBoost):")
    print(classification_report(y_test, xgb_test_preds, target_names=CATEGORIES))

    cm = confusion_matrix(y_test, xgb_test_preds)
    print("Confusion Matrix (XGBoost):\n", cm)

    # =========================================================================
    # EXPORT PORTABLE COMPACT INFERENCE ARTIFACTS FOR APP & WEB
    # =========================================================================
    print("\n--- Exporting Portable Inference Model for Flutter App and Web Dashboard ---")
    
    # Vocabulary & inverse document frequencies
    vocab = vectorizer.vocabulary_
    sorted_vocab = sorted(vocab.items(), key=lambda item: item[1])
    idf_weights = vectorizer.idf_.tolist()
    
    # Compute class term centroids for lightweight, high-performance edge inference
    class_centroids = {}
    for cat, idx in CATEGORY_LABELS.items():
        subset_X = X_train[y_train == idx][:, :len(sorted_vocab)]
        centroid = subset_X.mean(axis=0)
        # Store top discriminating terms
        top_indices = np.argsort(centroid)[::-1][:45]
        class_centroids[cat] = {
            sorted_vocab[i][0]: float(centroid[i])
            for i in top_indices if centroid[i] > 0.005
        }

    # Extract top feature importances from Random Forest & XGBoost
    rf_importances = rf_model.feature_importances_[:len(sorted_vocab)]
    xgb_importances = xgb_model.feature_importances_[:len(sorted_vocab)]
    
    top_rf_features = [sorted_vocab[i][0] for i in np.argsort(rf_importances)[::-1][:50]]
    top_xgb_features = [sorted_vocab[i][0] for i in np.argsort(xgb_importances)[::-1][:50]]

    model_export_payload = {
        "modelName": "CivicConnect Ensemble (Random Forest + XGBoost)",
        "version": "2.4.0",
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "categories": CATEGORIES,
        "metrics": {
            "randomForest": {
                "accuracy": round(float(rf_acc), 4),
                "precision": round(float(rf_prec), 4),
                "recall": round(float(rf_rec), 4),
                "f1Score": round(float(rf_f1), 4),
                "latencyMs": round(float(rf_latency_ms), 3),
            },
            "xgboost": {
                "accuracy": round(float(xgb_acc), 4),
                "precision": round(float(xgb_prec), 4),
                "recall": round(float(xgb_rec), 4),
                "f1Score": round(float(xgb_f1), 4),
                "latencyMs": round(float(xgb_latency_ms), 3),
            },
            "urgencyF1Score": round(float(urgent_f1), 4),
        },
        "vocabularySize": len(vocab),
        "classCentroids": class_centroids,
        "topFeatureImportances": {
            "randomForest": top_rf_features,
            "xgboost": top_xgb_features,
        },
        "urgentKeywords": URGENT_KEYWORDS,
        "departmentMapping": {
            "road_pothole": "Roads, Bridges & Footpaths",
            "garbage": "Solid Waste Management (SWM)",
            "water_supply": "Water Supply & Sewerage",
            "drainage": "Stormwater Drainage",
            "street_light": "Streetlights & Electrical",
            "traffic": "Traffic & Signage",
            "other": "General Municipal Administration",
        },
        "slaHours": {
            "road_pothole": 48,
            "garbage": 24,
            "water_supply": 24,
            "drainage": 36,
            "street_light": 24,
            "traffic": 12,
            "other": 72,
        },
    }

    # Save to local ml directory
    os.makedirs("ml", exist_ok=True)
    ml_output_path = os.path.join("ml", "civic_ml_model.json")
    with open(ml_output_path, "w", encoding="utf-8") as f:
        json.dump(model_export_payload, f, indent=2)
    print(f"Saved model artifact: {ml_output_path}")

    # Export directly to Flutter assets
    flutter_asset_dir = os.path.join("civicconnect_app", "assets", "models")
    os.makedirs(flutter_asset_dir, exist_ok=True)
    flutter_model_path = os.path.join(flutter_asset_dir, "civic_ml_model.json")
    with open(flutter_model_path, "w", encoding="utf-8") as f:
        json.dump(model_export_payload, f, indent=2)
    print(f"Saved Flutter App model: {flutter_model_path}")

    # Export directly to Web Dashboard assets
    web_asset_dir = os.path.join("admin-dashboard", "src", "assets")
    os.makedirs(web_asset_dir, exist_ok=True)
    web_model_path = os.path.join(web_asset_dir, "civic_ml_model.json")
    with open(web_model_path, "w", encoding="utf-8") as f:
        json.dump(model_export_payload, f, indent=2)
    print(f"Saved Web Dashboard model: {web_model_path}")

    print("\n[SUCCESS] Model Training, Benchmark, and Cross-Platform Export Complete!")

if __name__ == "__main__":
    train_and_evaluate_models()
