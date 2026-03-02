import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, classification_report

def create_dirs():
    os.makedirs('static/images', exist_size=True)
    os.makedirs('models', exist_size=True)

def load_data(filepath):
    print(f"Loading data from {filepath}...")
    df = pd.read_csv(filepath)
    return df

def perform_eda(df):
    print("Performing EDA and generating visualizations...")
    os.makedirs('static/images', exist_ok=True)
    
    # 1. Target Distribution
    plt.figure(figsize=(6,4))
    sns.countplot(x='Potability', data=df, palette='Set2')
    plt.title('Distribution of Water Potability')
    plt.savefig('static/images/target_distribution.png')
    plt.close()

    # 2. Correlation Heatmap
    plt.figure(figsize=(10,8))
    sns.heatmap(df.corr(), annot=True, cmap='coolwarm', fmt=".2f", linewidths=0.5)
    plt.title('Feature Correlation Heatmap')
    plt.savefig('static/images/correlation_heatmap.png')
    plt.close()

    # 3. Missing Values Bar Chart
    plt.figure(figsize=(8,5))
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    if not missing.empty:
        sns.barplot(x=missing.index, y=missing.values, palette='viridis')
        plt.title('Missing Values per Feature')
        plt.ylabel('Count')
        plt.savefig('static/images/missing_values.png')
    plt.close()

def build_preprocessing_pipeline():
    # SimpleImputer replaces NaN with median, StandardScaler scales data
    pipeline = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])
    return pipeline

def train_and_evaluate(df):
    print("Preparing data for training...")
    X = df.drop('Potability', axis=1)
    y = df['Potability']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    preprocessor = build_preprocessing_pipeline()
    X_train_processed = preprocessor.fit_transform(X_train)
    X_test_processed = preprocessor.transform(X_test)

    # Save the preprocessor
    os.makedirs('models', exist_ok=True)
    joblib.dump(preprocessor, 'models/preprocessor.joblib')
    print("Preprocessor saved to models/preprocessor.joblib")

    models = {
        'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
        'Random Forest': RandomForestClassifier(random_state=42, n_estimators=100),
        'XGBoost': XGBClassifier(random_state=42, use_label_encoder=False, eval_metric='logloss')
    }

    results = []
    best_model = None
    best_acc = 0
    best_model_name = ""

    print("Training models...")
    for name, model in models.items():
        model.fit(X_train_processed, y_train)
        y_pred = model.predict(X_test_processed)
        
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred)
        rec = recall_score(y_test, y_pred)
        
        results.append({
            'Model': name,
            'Accuracy': acc,
            'Precision': prec,
            'Recall': rec
        })
        print(f"{name} -> Accuracy: {acc:.4f}, Precision: {prec:.4f}, Recall: {rec:.4f}")

        if acc > best_acc:
            best_acc = acc
            best_model = model
            best_model_name = name

    print(f"\nBest Model selected: {best_model_name} with Accuracy {best_acc:.4f}")
    
    # Save best model
    joblib.dump(best_model, 'models/best_model.joblib')
    print("Best model saved to models/best_model.joblib")

    # Save results to a CSV for the dashboard to read if needed
    results_df = pd.DataFrame(results)
    results_df.to_csv('models/model_metrics.csv', index=False)
    
    return results_df

if __name__ == "__main__":
    df = load_data('water_potability.csv')
    perform_eda(df)
    train_and_evaluate(df)
    print("Pipeline execution completed successfully.")
