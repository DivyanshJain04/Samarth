from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Dict, Optional, List
from documentProcessor import DocumentProcessor
from embedding_indexer import EmbeddingIndexer
from rag_chain import RAGChain
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="FarmerAssist AI",
    description="Agricultural Data Analysis System",
    version="1.0.0"
)

# Templates configuration
templates = Jinja2Templates(directory="templates")

class QueryRequest(BaseModel):
    question: str
    context: Optional[Dict] = None

class QueryResponse(BaseModel):
    answer: str
    sources: List[str]
    confidence: float

# Initialize components
processor = DocumentProcessor(os.getenv("DATA_GOV_IN_API_KEY"))
indexer = EmbeddingIndexer()
vectorstore = None
rag_chain = None

@app.post("/query/", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    global vectorstore, rag_chain
    
    try:
        # Process the query to get relevant documents
        documents = processor.process_query(request.context or {})
        
        # Create or update vectorstore
        if not vectorstore:
            vectorstore = indexer.create_vectorstore(documents)
            rag_chain = RAGChain(vectorstore)
        else:
            # Add new documents to existing vectorstore
            vectorstore.add_documents(documents)
            
        # Process the query
        response = rag_chain.process_agricultural_query(
            request.question,
            request.context
        )
        
        return QueryResponse(
            answer=response["answer"],
            sources=response["sources"],
            confidence=response["confidence"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the web UI"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "1.0.0"}
