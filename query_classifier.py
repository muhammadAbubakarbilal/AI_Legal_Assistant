import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import classification_report, accuracy_score
from sklearn.pipeline import Pipeline
import pickle
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
import string

class QueryClassifier:
    def __init__(self):
        """
        Initialize the Query Classification system
        """
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2),
            lowercase=True
        )
        self.classifier = RandomForestClassifier(n_estimators=100, random_state=42)
        self.pipeline = None
        self.is_trained = False
        
        # Download required NLTK data
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
            
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords')
            
        try:
            nltk.data.find('corpora/wordnet')
        except LookupError:
            nltk.download('wordnet')
            
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
    def preprocess_text(self, text):
        """
        Preprocess the input text for classification
        
        Args:
            text: Input text to preprocess
            
        Returns:
            Preprocessed text
        """
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Tokenize
        tokens = word_tokenize(text)
        
        # Remove stopwords and lemmatize
        tokens = [
            self.lemmatizer.lemmatize(token) 
            for token in tokens 
            if token not in self.stop_words and len(token) > 2
        ]
        
        return ' '.join(tokens)
    
    def load_dataset(self, csv_path):
        """
        Load the legal dataset for training the classifier
        
        Args:
            csv_path: Path to the legal dataset CSV
            
        Returns:
            Tuple of (processed_texts, labels)
        """
        df = pd.read_csv(csv_path)
        
        # Get the text and categories
        texts = df['Text'].fillna('') + ' ' + df['Summary'].fillna('')
        labels = df['Category']
        
        # Preprocess texts
        processed_texts = [self.preprocess_text(text) for text in texts]
        
        return processed_texts, labels
    
    def train(self, csv_path):
        """
        Train the query classification model
        
        Args:
            csv_path: Path to the legal dataset CSV
        """
        print("Loading dataset for training...")
        texts, labels = self.load_dataset(csv_path)
        
        # Create and train the pipeline
        self.pipeline = Pipeline([
            ('vectorizer', self.vectorizer),
            ('classifier', self.classifier)
        ])
        
        print("Training the model...")
        self.pipeline.fit(texts, labels)
        
        # Test accuracy
        predictions = self.pipeline.predict(texts)
        accuracy = accuracy_score(labels, predictions)
        print(f"Training accuracy: {accuracy:.4f}")
        
        # Print classification report
        print("\nClassification Report:")
        print(classification_report(labels, predictions))
        
        self.is_trained = True
        print("Model training completed!")
    
    def predict_category(self, query):
        """
        Predict the category of a user query
        
        Args:
            query: User query text
            
        Returns:
            Predicted category
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Preprocess the query
        processed_query = self.preprocess_text(query)
        
        # Make prediction
        prediction = self.pipeline.predict([processed_query])[0]
        probability = self.pipeline.predict_proba([processed_query])[0]
        
        # Get class probabilities
        classes = self.pipeline.classes_
        prob_dict = dict(zip(classes, probability))
        
        return prediction, prob_dict
    
    def save_model(self, model_path):
        """
        Save the trained model to disk
        
        Args:
            model_path: Path to save the model
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        with open(model_path, 'wb') as f:
            pickle.dump(self.pipeline, f)
        
        print(f"Model saved to {model_path}")
    
    def load_model(self, model_path):
        """
        Load a trained model from disk
        
        Args:
            model_path: Path to load the model from
        """
        with open(model_path, 'rb') as f:
            self.pipeline = pickle.load(f)
        
        self.is_trained = True
        print(f"Model loaded from {model_path}")

def main():
    """
    Main function to train and test the query classifier
    """
    print("Initializing Query Classification System...")
    
    # Initialize classifier
    classifier = QueryClassifier()
    
    # Train the model
    csv_path = "legal_ai_project/data/processed/legal_dataset.csv"
    classifier.train(csv_path)
    
    # Save the trained model
    model_path = "legal_ai_project/models/query_classifier.pkl"
    import os
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    classifier.save_model(model_path)
    
    # Test the classifier with sample queries
    test_queries = [
        "What are the penalties for theft?",
        "How to file for divorce?",
        "What is the punishment for murder?",
        "Property rights in Pakistan",
        "Cybercrime regulations"
    ]
    
    print("\nTesting query classification:")
    print("-" * 50)
    
    for query in test_queries:
        category, probabilities = classifier.predict_category(query)
        print(f"Query: '{query}'")
        print(f"Predicted Category: {category}")
        print(f"Probabilities: {probabilities}")
        print("-" * 50)

if __name__ == "__main__":
    main()