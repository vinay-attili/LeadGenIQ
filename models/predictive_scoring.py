import os
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, accuracy_score, precision_score, recall_score, f1_score
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

def build_predictive_lead_scoring_model(data_path=None):
    if data_path is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_path = os.path.join(base_dir, 'data', 'leadgen_raw.csv')

    print(f"[LeadGenIQ ML] Loading dataset from {data_path}...")
    df = pd.read_csv(data_path)

    # Feature Engineering
    df['engagement_velocity'] = df['website_visits'] + (df['pricing_page_visits'] * 3) + (df['content_downloads'] * 2)
    df['email_intent_score'] = df['email_open_rate'] * 0.4 + df['email_click_rate'] * 0.6
    
    # Feature selections
    numeric_features = [
        'annual_revenue_usd', 'website_visits', 'pricing_page_visits', 
        'content_downloads', 'email_open_rate', 'email_click_rate', 
        'demo_requested', 'webinar_attended', 'decision_maker_involved',
        'engagement_velocity', 'email_intent_score'
    ]
    
    categorical_features = ['industry', 'company_size', 'lead_source']
    target = 'converted'

    X = df[numeric_features + categorical_features]
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # Pipeline transformers
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_features)
        ]
    )

    models = {
        'RandomForest': RandomForestClassifier(n_estimators=150, max_depth=10, random_state=42),
        'GradientBoosting': GradientBoostingClassifier(n_estimators=100, learning_rate=0.08, random_state=42),
        'LogisticRegression': LogisticRegression(max_iter=1000, random_state=42)
    }

    results = {}
    best_model_name = None
    best_auc = 0.0
    best_pipeline = None

    print("[LeadGenIQ ML] Training & evaluating predictive scoring algorithms...")

    for name, clf in models.items():
        pipeline = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('classifier', clf)
        ])
        
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)
        y_prob = pipeline.predict_proba(X_test)[:, 1]

        auc = roc_auc_score(y_test, y_prob)
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred)
        rec = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)

        results[name] = {
            'ROC_AUC': round(auc, 4),
            'Accuracy': round(acc, 4),
            'Precision': round(prec, 4),
            'Recall': round(rec, 4),
            'F1_Score': round(f1, 4)
        }
        
        print(f"  - {name}: ROC-AUC={auc:.4f}, Accuracy={acc:.4f}, Precision={prec:.4f}, Recall={rec:.4f}")

        if auc > best_auc:
            best_auc = auc
            best_model_name = name
            best_pipeline = pipeline

    print(f"\n[LeadGenIQ ML] Selected Best Model: {best_model_name} (ROC-AUC: {best_auc:.4f})")

    # Score full dataset with best pipeline
    df['conversion_probability'] = best_pipeline.predict_proba(X)[:, 1]
    df['lead_score'] = (df['conversion_probability'] * 100).round().astype(int)

    def assign_tier(score):
        if score >= 80:
            return 'Hot (80-100)'
        elif score >= 50:
            return 'Warm (50-79)'
        else:
            return 'Cold (0-49)'

    df['priority_tier'] = df['lead_score'].apply(assign_tier)

    # Save model artifact
    models_dir = os.path.dirname(os.path.abspath(__file__))
    model_save_path = os.path.join(models_dir, 'lead_scoring_model.pkl')
    joblib.dump(best_pipeline, model_save_path)
    print(f"[LeadGenIQ ML] Saved trained model pipeline to {model_save_path}")

    # Export processed dataset with scores
    processed_csv_path = os.path.join(os.path.dirname(data_path), 'leadgen_scored.csv')
    df.to_csv(processed_csv_path, index=False)
    print(f"[LeadGenIQ ML] Saved scored dataset to {processed_csv_path}")

    return best_pipeline, results, df

if __name__ == '__main__':
    build_predictive_lead_scoring_model()
