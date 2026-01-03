# AI Legal Assistant

A machine learning-powered AI Legal Assistant capable of understanding legal queries and providing step-by-step guidance with references to relevant laws and sections.

## Features

- Legal query classification (Civil, Criminal, Family, Cyber Crime, etc.)
- Semantic search through 5,322 legal document chunks using FAISS vector database
- Web UI for easy interaction with the legal assistant
- Optional LLM integration with Google Gemini for enhanced responses
- Proper legal disclaimers and citations

## Project Structure

```
legal_documents/
├── legal_ai_project/             # Organized project structure
│   ├── data/
│   │   └── processed/
│   │       ├── legal_dataset.csv           # Original legal dataset
│   │       └── vectorized_data/
│   │           ├── legal_faiss.index       # FAISS vector database
│   │           └── legal_metadata.pkl      # Metadata mapping
│   ├── models/
│   │   └── query_classifier.pkl           # Trained classifier
│   └── requirements.txt
├── static/                       # Static files for web app
├── templates/                    # HTML templates
│   └── index.html               # Web UI template
├── main.py                      # FastAPI application
├── legal_assistant.py           # Core legal assistant logic
├── query_classifier.py          # Query classification system
├── requirements.txt             # Dependencies
└── .env                         # Environment variables (not included in repo)
```

## Setup

1. Clone the repository
2. Create a virtual environment:
   ```
   python -m venv legal_ai_env
   ```
3. Activate the virtual environment:
   - Windows: `legal_ai_env\Scripts\activate`
   - Linux/Mac: `source legal_ai_env/bin/activate`
4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
5. Set up your environment variables:
   - Create a `.env` file in the root directory
   - Add your Google API key (optional):
     ```
     GOOGLE_API_KEY=your_gemini_api_key_here
     ```

## Usage

Start the server:
```
uvicorn main:app --host 0.0.0.0 --port 3000
```

Access the web interface at `http://localhost:3000`

API documentation available at `http://localhost:3000/docs`

## API Endpoints

- `GET /` - Web UI
- `POST /query` - Process legal queries
- `GET /health` - Health check
- `GET /categories` - Get legal categories

## Technologies Used

- FastAPI - Web framework
- FAISS - Vector similarity search
- Sentence Transformers - Semantic embeddings
- Scikit-learn - Machine learning
- Google Gemini API - LLM integration (optional)
- Jinja2 - Template rendering

## Legal Disclaimer

This system provides information for educational purposes only and is not a substitute for professional legal advice. Always consult with a qualified attorney for legal matters.