import os
import sys
import pandas as pd
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report

# Add parent directory to sys.path to allow importing from utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.preprocess import preprocess_text

def train():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dataset_path = os.path.join(base_dir, 'dataset', 'spam.csv')
    
    if not os.path.exists(dataset_path):
        print(f"Error: Dataset not found at {dataset_path}")
        return False
        
    df = pd.read_csv(dataset_path)
    print(f"Loaded dataset with {df.shape[0]} rows.")
    
    print("Preprocessing text dataset...")
    df['cleaned_text'] = df['text'].apply(preprocess_text)
    
    # Filter out empty or whitespace-only records
    df = df[df['cleaned_text'].str.strip() != '']
    
    X = df['cleaned_text']
    y = df['label']
    
    print("Extracting TF-IDF features...")
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    X_vectorized = vectorizer.fit_transform(X)
    
    print("Training Multinomial Naive Bayes model...")
    model = MultinomialNB()
    model.fit(X_vectorized, y)
    
    # Evaluate performance on the training set
    predictions = model.predict(X_vectorized)
    acc = accuracy_score(y, predictions)
    print(f"Model Training Accuracy: {acc * 100:.2f}%")
    print("\nClassification Report:")
    print(classification_report(y, predictions))
    
    # Create models folder and save PKL files
    models_dir = os.path.join(base_dir, 'models')
    os.makedirs(models_dir, exist_ok=True)
    
    joblib.dump(vectorizer, os.path.join(models_dir, 'vectorizer.pkl'))
    joblib.dump(model, os.path.join(models_dir, 'model.pkl'))
    print("Model and Vectorizer saved successfully in models/ directory.")
    return True

if __name__ == '__main__':
    train()
