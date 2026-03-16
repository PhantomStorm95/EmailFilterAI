import json
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error
import joblib

def load_data(filepath):
    with open(filepath, 'r') as f:
        data = json.load(f)
    return pd.DataFrame(data)

def preprocess_data(df):
    # Combine relevant fields into one string per email
    df['text'] = df['subject'].fillna('') + ' ' + df['from'].fillna('') + ' ' + df['body'].fillna('')
    return df[['text', 'label']]

def main():
    df = load_data('emails_fixed.json')
    df = preprocess_data(df)

    X = df['text']
    y = df['label']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer()),
        ('regressor', Ridge())  # or LinearRegression()
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)
    mse = mean_squared_error(y_test, predictions)
    print(f"Mean Squared Error: {mse:.4f}")

    joblib.dump(pipeline, 'email_model.pkl')
    print("Model saved to email_model.pkl")

if __name__ == "__main__":
    main()
