import pandas as pd
import numpy as np
import faiss
import pickle
from sentence_transformers import SentenceTransformer
import re
from query_classifier import QueryClassifier

class LegalAssistant:
    def __init__(self):
        """
        Initialize the complete Legal Assistant system
        """
        print("Initializing Legal Assistant System...")
        
        # Initialize the sentence transformer model for embeddings
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        print("Model loaded.")
        
        # Initialize query classifier
        self.classifier = QueryClassifier()
        self.classifier.load_model("legal_ai_project/models/query_classifier.pkl")
        print("Query classifier loaded.")
        
        # Load FAISS index and metadata
        self.index = faiss.read_index("legal_ai_project/data/processed/vectorized_data/legal_faiss.index")
        print(f"FAISS index loaded with {self.index.ntotal} vectors.")
        
        with open("legal_ai_project/data/processed/vectorized_data/legal_metadata.pkl", 'rb') as f:
            self.metadata = pickle.load(f)
        print(f"Metadata loaded with {len(self.metadata)} entries.")
        
        print("Legal Assistant initialized successfully!")
    
    def retrieve_laws(self, query, top_k=5):
        """
        Retrieve top-k relevant legal sections for a query
        
        Args:
            query: User query string
            top_k: Number of top results to return (default 5)
            
        Returns:
            List of top-k relevant legal sections with metadata
        """
        # Generate embedding for query
        query_embedding = self.model.encode([query])
        faiss.normalize_L2(query_embedding)
        
        # Search in FAISS index
        scores, indices = self.index.search(query_embedding.astype('float32'), top_k)
        
        # Get results with metadata
        results = []
        for i in range(len(indices[0])):
            idx = indices[0][i]
            score = scores[0][i]
            
            if idx < len(self.metadata):
                results.append({
                    'metadata': self.metadata[idx],
                    'similarity_score': float(score),
                    'rank': i + 1
                })
        
        return results
    
    def predict_category(self, query):
        """
        Predict the category of a user query
        
        Args:
            query: User query text
            
        Returns:
            Predicted category
        """
        category, probabilities = self.classifier.predict_category(query)
        return category
    
    def generate_response(self, query):
        """
        Generate a complete response for a user query
        
        Args:
            query: User query string
            
        Returns:
            Formatted response with legal information
        """
        # Check if query is legal-related
        legal_related = self._is_legal_query(query)
        
        if not legal_related:
            response = f"Query: '{query}'\n\n"
            response += "❌ Query Not Processed\n\n"
            response += "⚠️ Disclaimer: This AI Legal Assistant can only answer questions related to Pakistani law.\n\n"
            response += "The query you entered does not appear to be related to legal matters.\n"
            response += "Please ask legal questions such as:\n"
            response += "- Questions about criminal law\n"
            response += "- Questions about civil law\n"
            response += "- Questions about family law\n"
            response += "- Questions about cybercrime law\n"
            response += "- Questions about constitutional law\n\n"
            return response
        
        # Predict category
        category = self.predict_category(query)
        
        # Retrieve relevant laws
        retrieval_results = self.retrieve_laws(query, top_k=5)
        
        # Build response
        response = f"Query: '{query}'\n"
        response += f"Category: {category}\n\n"
        response += "⚠️ Disclaimer: This is not a substitute for a licensed lawyer\n\n"
        
        if not retrieval_results:
            response += "No relevant legal sections found for your query.\n\n"
            return response
        
        response += f"Top {len(retrieval_results)} Relevant Legal Sections:\n\n"
        
        for result in retrieval_results:
            meta = result['metadata']
            score = result['similarity_score']
            
            response += f"{result['rank']}. {meta['original_id']} ({meta['category']})\n"
            response += f"   Score: {score:.4f}\n"
            response += f"   Content: {meta['chunk_text'][:200]}...\n\n"
        
        response += "Step-by-step guidance:\n"
        response += "1. Review the relevant legal sections above\n"
        response += "2. Understand the specific provisions that apply to your situation\n"
        response += "3. Consider consulting with a licensed lawyer for personalized advice\n"
        response += "4. Ensure compliance with all applicable laws and regulations\n\n"
        
        return response
    
    def _is_legal_query(self, query):
        """
        Check if a query is related to legal matters
        """
        query_lower = query.lower()
        
        # Keywords that suggest legal relevance
        legal_keywords = [
            'law', 'legal', 'act', 'section', 'crime', 'criminal', 'civil', 'court', 'judge',
            'penalty', 'punishment', 'offence', 'offense', 'arrest', 'charges', 'trial',
            'evidence', 'witness', 'plaintiff', 'defendant', 'petition', 'appeal', 'verdict',
            'sentence', 'jail', 'prison', 'bail', 'bond', 'counsel', 'attorney', 'lawyer',
            'constitution', 'constitutional', 'contract', 'property', 'inheritance', 'marriage',
            'divorce', 'custody', 'alimony', 'cyber', 'fraud', 'theft', 'murder', 'murder',
            'robbery', 'kidnapping', 'terrorism', 'terrorism', 'ppc', 'cpc', 'crpc', 'qanun',
            'evidence', 'procedure', 'rights', 'duties', 'obligations', 'liability', 'suit',
            'complaint', 'case', 'precedent', 'statute', 'regulation', 'ordinance', 'decree',
            'injunction', 'subpoena', 'affidavit', 'writ', 'habeas', 'custody', 'guardian',
            'guardianship', 'adoption', 'will', 'testament', 'trust', 'partnership', 'company',
            'corporate', 'tax', 'revenue', 'customs', 'excise', 'immigration', 'visa', 'citizenship'
        ]
        
        # Keywords that suggest non-legal relevance
        non_legal_keywords = [
            'weather', 'temperature', 'rain', 'sunny', 'cloudy', 'hot', 'cold', 'season',
            'food', 'recipe', 'cooking', 'restaurant', 'movie', 'film', 'actor', 'actress',
            'music', 'song', 'singer', 'dance', 'sports', 'football', 'cricket', 'hockey',
            'tennis', 'game', 'play', 'team', 'score', 'match', 'player', 'athlete',
            'health', 'doctor', 'medicine', 'disease', 'treatment', 'hospital', 'patient',
            'medicine', 'medical', 'symptom', 'cure', 'therapy', 'virus', 'bacteria',
            'technology', 'computer', 'software', 'hardware', 'internet', 'website', 'app',
            'phone', 'mobile', 'smartphone', 'laptop', 'tablet', 'gadget', 'device',
            'education', 'school', 'college', 'university', 'student', 'teacher', 'professor',
            'class', 'exam', 'test', 'grade', 'degree', 'subject', 'course', 'study',
            'travel', 'tourism', 'vacation', 'trip', 'hotel', 'flight', 'airplane', 'train',
            'bus', 'car', 'driving', 'license', 'money', 'currency', 'price', 'cost', 'expense',
            'shopping', 'buy', 'sell', 'purchase', 'market', 'stock', 'investment', 'finance'
        ]
        
        # Check for legal keywords
        legal_matches = [keyword for keyword in legal_keywords if keyword in query_lower]
        
        # Check for non-legal keywords
        non_legal_matches = [keyword for keyword in non_legal_keywords if keyword in query_lower]
        
        # If there are non-legal keywords and no legal keywords, it's likely not a legal query
        if non_legal_matches and not legal_matches:
            return False
        
        # If there are legal keywords, it's likely a legal query
        if legal_matches:
            return True
        
        # Default to being permissive if unsure
        return True

def main():
    """
    Main function to demonstrate the complete system
    """
    print("Initializing Legal Assistant...")
    
    # Initialize the legal assistant
    assistant = LegalAssistant()
    
    # Test queries
    test_queries = [
        "What are the penalties for theft?",
        "Divorce laws in Pakistan",
        "Property rights",
        "Cybercrime regulations"
    ]
    
    print("\n" + "="*70)
    print("DEMONSTRATING COMPLETE QUERY → RESPONSE FLOW")
    print("="*70)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\nTest {i}:")
        print("-" * 50)
        
        # Generate response
        response = assistant.generate_response(query)
        print(response)
        print("-" * 50)
    
    print("\n" + "="*70)
    print("COMPLETE SYSTEM DEMONSTRATION FINISHED")
    print("="*70)

if __name__ == "__main__":
    main()