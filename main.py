from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional
import os
import re

# Try to import Google Generative AI, but handle gracefully if not available
try:
    import google.generativeai as genai
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    if GOOGLE_API_KEY:
        genai.configure(api_key=GOOGLE_API_KEY)
        model = genai.GenerativeModel('gemini-pro')
    else:
        model = None
        print("Warning: GOOGLE_API_KEY not found. LLM integration will be disabled.")
except ImportError:
    print("Warning: google-generativeai not installed. LLM integration will be disabled.")
    model = None

from legal_assistant import LegalAssistant
import json

# Initialize FastAPI app
app = FastAPI(
    title="AI Legal Assistant",
    description="A machine learning-powered AI Legal Assistant capable of understanding legal queries and providing step-by-step guidance with references to relevant laws and sections.",
    version="1.0.0"
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize templates
templates = Jinja2Templates(directory="templates")

# Initialize the legal assistant
legal_assistant = LegalAssistant()

# Legal keywords for query validation
LEGAL_KEYWORDS = [
    'law', 'legal', 'court', 'judge', 'lawyer', 'attorney', 'case', 'section', 'act', 'code',
    'penalty', 'punishment', 'fine', 'imprisonment', 'jail', 'prison', 'sentence', 'conviction',
    'crime', 'criminal', 'civil', 'theft', 'murder', 'assault', 'fraud', 'robbery', 'burglary',
    'divorce', 'marriage', 'property', 'contract', 'agreement', 'rights', 'liability', 'damages',
    'sue', 'lawsuit', 'litigation', 'trial', 'evidence', 'witness', 'testimony', 'verdict',
    'appeal', 'bail', 'bond', 'warrant', 'arrest', 'charge', 'prosecution', 'defense',
    'constitution', 'statute', 'regulation', 'ordinance', 'jurisdiction', 'procedure',
    'cybercrime', 'cyber', 'family', 'inheritance', 'will', 'estate', 'custody', 'alimony',
    'pakistan', 'ppc', 'crpc', 'cpc', 'penal', 'procedure', 'offence', 'offense', 'violation',
    'legal advice', 'legal help', 'what does law say', 'according to law', 'legally',
    'قانون', 'عدالت', 'جج', 'وکیل', 'مقدمہ', 'سزا', 'جرم', 'حق', 'طلاق', 'شادی', 'جائیداد'
]

# Non-legal keywords that should be rejected
NON_LEGAL_KEYWORDS = [
    'weather', 'recipe', 'cooking', 'food', 'restaurant', 'movie', 'music', 'sports', 'game',
    'travel', 'vacation', 'hotel', 'shopping', 'fashion', 'beauty', 'health', 'medicine',
    'technology', 'computer', 'programming', 'software', 'hardware', 'internet', 'social media',
    'entertainment', 'celebrity', 'news', 'politics', 'economy', 'business', 'finance',
    'education', 'school', 'university', 'science', 'math', 'physics', 'chemistry', 'biology'
]

def is_legal_query(query: str) -> bool:
    """
    Check if the query is related to legal matters - STRICT validation
    """
    query_lower = query.lower().strip()
    
    # IMMEDIATE REJECTION for obvious non-legal content
    non_legal_indicators = [
        'weather', 'temperature', 'rain', 'sunny', 'cloudy', 'forecast', 'climate',
        'recipe', 'cooking', 'food', 'restaurant', 'eat', 'drink', 'meal',
        'movie', 'film', 'music', 'song', 'entertainment', 'celebrity', 'actor',
        'sports', 'game', 'football', 'cricket', 'match', 'score', 'team',
        'travel', 'vacation', 'hotel', 'tourism', 'visit', 'trip',
        'shopping', 'buy', 'sell', 'price', 'market', 'store', 'product',
        'health', 'medicine', 'doctor', 'hospital', 'disease', 'treatment',
        'technology', 'computer', 'software', 'internet', 'website', 'app',
        'education', 'school', 'university', 'study', 'exam', 'student',
        'science', 'math', 'physics', 'chemistry', 'biology', 'history'
    ]
    
    # If ANY non-legal indicator is found, immediately reject
    for indicator in non_legal_indicators:
        if indicator in query_lower:
            return False
    
    # Must have at least one STRONG legal keyword
    strong_legal_keywords = [
        'law', 'legal', 'court', 'judge', 'lawyer', 'attorney', 'case', 'section', 'act', 'code',
        'penalty', 'punishment', 'fine', 'imprisonment', 'jail', 'prison', 'sentence', 'conviction',
        'crime', 'criminal', 'civil', 'theft', 'murder', 'assault', 'fraud', 'robbery', 'burglary',
        'divorce', 'marriage', 'property rights', 'contract', 'agreement', 'liability', 'damages',
        'sue', 'lawsuit', 'litigation', 'trial', 'evidence', 'witness', 'testimony', 'verdict',
        'appeal', 'bail', 'bond', 'warrant', 'arrest', 'charge', 'prosecution', 'defense',
        'constitution', 'statute', 'regulation', 'ordinance', 'jurisdiction', 'procedure',
        'cybercrime', 'family law', 'inheritance', 'will', 'estate', 'custody', 'alimony',
        'ppc', 'crpc', 'cpc', 'penal code', 'offence', 'offense', 'violation',
        'legal advice', 'legal help', 'legal guidance', 'legal rights'
    ]
    
    # Check for strong legal keywords
    has_legal_keyword = False
    for keyword in strong_legal_keywords:
        if keyword in query_lower:
            has_legal_keyword = True
            break
    
    if not has_legal_keyword:
        return False
    
    # Additional validation: check for legal question patterns
    legal_patterns = [
        r'\b(what|how|when|where|why).*(law|legal|court|penalty|punishment|fine|crime|rights?)\b',
        r'\b(can i|should i|may i).*(sue|file|charge|prosecute|defend)\b',
        r'\b(is it legal|is it illegal|against the law)\b',
        r'\b(punishment for|penalty for|sentence for)\b',
        r'\b(according to.*law|under.*law|law says)\b',
        r'\b(legal advice|legal help|legal guidance)\b',
        r'\bsection.*\d+.*\b(ppc|crpc|cpc|penal|code)\b'
    ]
    
    for pattern in legal_patterns:
        if re.search(pattern, query_lower):
            return True
    
    # If we have legal keywords, do final validation
    return has_legal_keyword

def validate_query_relevance(query: str, retrieval_results: List, similarity_threshold: float = 0.65) -> bool:
    """
    Validate if the query has relevant results from the legal database
    """
    if not retrieval_results:
        return False
    
    # Check if the best match has a reasonable similarity score
    best_score = retrieval_results[0]['similarity_score'] if retrieval_results else 0
    
    # For queries with very low similarity, always reject
    if best_score < 0.4:
        return False
    
    # For medium similarity scores, be more strict
    if best_score < similarity_threshold:
        # Check if query contains very specific legal terms that might justify lower similarity
        specific_legal_terms = ['section', 'ppc', 'crpc', 'cpc', 'penal code', 'theft', 'murder', 'divorce', 'court']
        query_lower = query.lower()
        
        has_specific_terms = any(term in query_lower for term in specific_legal_terms)
        if not has_specific_terms:
            return False
    
    return best_score >= 0.4  # Minimum threshold for any legal query

def contains_inappropriate_content(query: str) -> bool:
    """
    Check for inappropriate or harmful content
    """
    inappropriate_patterns = [
        r'\b(how to.*kill|how to.*murder|how to.*harm)\b',
        r'\b(bomb|explosive|weapon|gun|knife).*making\b',
        r'\b(illegal.*drug|drug.*dealing|smuggling)\b',
        r'\b(hack|hacking|fraud.*method|scam.*method)\b'
    ]
    
    query_lower = query.lower()
    for pattern in inappropriate_patterns:
        if re.search(pattern, query_lower):
            return True
    
    return False

class QueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5

class LegalSection(BaseModel):
    section_id: str
    category: str
    content: str
    similarity_score: float

class QueryResponse(BaseModel):
    query: str
    category: str
    top_sections: List[LegalSection]
    response: str
    disclaimer: str

@app.post("/query", response_model=QueryResponse)
def query_legal_assistant(request: QueryRequest):
    """
    Process a legal query and return relevant legal sections with a generated response
    """
    try:
        # Input validation
        query = request.query.strip()
        if not query:
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        if len(query) < 5:
            raise HTTPException(status_code=400, detail="Query is too short. Please provide a more detailed legal question.")
        
        if len(query) > 500:
            raise HTTPException(status_code=400, detail="Query is too long. Please keep it under 500 characters.")
        
        # Check for inappropriate content
        if contains_inappropriate_content(query):
            return QueryResponse(
                query=query,
                category="Inappropriate",
                top_sections=[],
                response="I cannot provide assistance with queries that may involve illegal activities or harmful content. Please ask legitimate legal questions about:\n\n• Understanding existing laws and regulations\n• Legal procedures and rights\n• Civil and criminal law matters\n• Family law and property rights\n\nFor legitimate legal concerns, please consult with a qualified lawyer.",
                disclaimer="⚠️ This system is designed to provide information about legal matters, not to assist with illegal activities"
            )
        
        # Check if query is legal-related
        if not is_legal_query(query):
            return QueryResponse(
                query=query,
                category="Non-Legal",
                top_sections=[],
                response="I'm sorry, but I can only assist with legal questions related to Pakistani law. Your query doesn't appear to be about legal matters.\n\n**I can help you with:**\n• Criminal law (theft, murder, assault, fraud, etc.)\n• Civil law (property rights, contracts, disputes, etc.)\n• Family law (divorce, marriage, custody, inheritance, etc.)\n• Legal procedures and court processes\n• Pakistani legal codes (PPC, CrPC, CPC)\n• Legal rights and obligations\n\n**Example questions:**\n• 'What are the penalties for theft in Pakistan?'\n• 'How to file for divorce under Pakistani law?'\n• 'What are property rights in Pakistan?'\n\nPlease rephrase your question to focus on Pakistani legal matters.",
                disclaimer="⚠️ I can only provide guidance on Pakistani legal matters"
            )
        
        # Get retrieval results first to check relevance
        retrieval_results = legal_assistant.retrieve_laws(query, request.top_k)
        
        # Check if the query has relevant results from our legal database
        if not validate_query_relevance(query, retrieval_results, similarity_threshold=0.60):
            return QueryResponse(
                query=query,
                category="Insufficient Match",
                top_sections=[],
                response="I couldn't find sufficiently relevant information in my legal database for your specific query.\n\n**This might be because:**\n• Your question is very specific and not covered in my current database\n• The terminology used doesn't match my training data\n• The topic might be outside the scope of Pakistani criminal and civil law\n\n**Please try:**\n• Rephrasing your question using simpler legal terms\n• Asking about broader legal concepts\n• Being more specific about Pakistani law\n• Using common legal terminology\n\n**My database covers:**\n• Pakistani Penal Code (PPC) - Criminal law\n• Code of Criminal Procedure (CrPC)\n• Code of Civil Procedure (CPC)\n• Common legal procedures and penalties\n\nFor highly specific or complex legal matters, I recommend consulting with a qualified Pakistani lawyer.",
                disclaimer="⚠️ My database covers Pakistani criminal and civil law sections. For specific legal advice, consult a licensed lawyer."
            )
        
        # Get category and basic response
        category = legal_assistant.predict_category(query)
        basic_response = legal_assistant.generate_response(query)
        
        # Format the legal sections
        legal_sections = []
        for result in retrieval_results:
            meta = result['metadata']
            legal_sections.append(LegalSection(
                section_id=meta['original_id'],
                category=meta['category'],
                content=meta['chunk_text'][:500] + "..." if len(meta['chunk_text']) > 500 else meta['chunk_text'],
                similarity_score=result['similarity_score']
            ))
        
        # Generate enhanced response
        enhanced_response = f"""**Legal Analysis Based on Pakistani Law:**

{basic_response}

**Important Legal Notes:**
• This information is based on Pakistani legal codes (PPC, CrPC, CPC)
• Laws may have been updated since my last training data
• Specific circumstances can significantly affect legal outcomes
• This is general information, not personalized legal advice

**Recommended Next Steps:**
1. Review the relevant legal sections provided above
2. Consider how they apply to your specific circumstances
3. Consult with a licensed Pakistani lawyer for personalized advice
4. Ensure you understand all applicable laws and procedures
5. Keep records of any legal documents or evidence related to your matter"""
        
        return QueryResponse(
            query=query,
            category=category,
            top_sections=legal_sections,
            response=enhanced_response,
            disclaimer="⚠️ Disclaimer: This is not a substitute for a licensed lawyer. Always consult with a qualified legal professional in Pakistan for advice specific to your situation."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred while processing your query: {str(e)}")

@app.get("/health")
def health_check():
    """
    Check if the API is running and the legal assistant is working
    """
    try:
        # Test the legal assistant with a simple query
        test_response = legal_assistant.generate_response("What is theft?")
        return {"status": "healthy", "legal_assistant": "ready", "database_sections": "5322"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

@app.get("/categories")
def get_categories():
    """
    Get the list of legal categories supported by the system
    """
    return {"categories": ["Civil", "Criminal"], "note": "Based on Pakistani legal codes (PPC, CrPC, CPC)"}

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)