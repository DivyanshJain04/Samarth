from langchain.chains import RetrievalQA
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os
from typing import Dict, List

load_dotenv()

class RAGChain:
    def __init__(self, vectorstore):
        self.vectorstore = vectorstore
        self.llm = self.get_llm()
        
    def get_llm(self):
        if os.getenv("GOOGLE_API_KEY"):
            return ChatGoogleGenerativeAI(
                model="gemini-2.0-flash",
                temperature=0.3,  # Slightly increased for more natural responses
                max_tokens=None,
                timeout=None,
                max_retries=2
            )
        else:
            raise ValueError("No valid API key found! Please set one in .env file.")

    def create_chain(self):
        # Enhanced retriever with more context
        retriever = self.vectorstore.as_retriever(
            search_kwargs={
                "k": 5,  # Increased for better context
                "fetch_k": 10,
                "score_threshold": 0.7
            }
        )
        
        # Create QA chain with agricultural/climate specific prompting
        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True,
            verbose=True
        )
        
        return qa_chain
        
    def process_agricultural_query(self, query: str, context: Dict = None) -> Dict:
        """Process agricultural specific queries with domain context"""
        # Add agricultural domain specific context
        enhanced_query = self._enhance_query_with_context(query, context)
        
        # Get response from chain
        qa_chain = self.create_chain()
        response = qa_chain({"query": enhanced_query})
        
        return {
            "answer": response["result"],
            "sources": self._extract_sources(response["source_documents"]),
            "confidence": self._calculate_confidence(response)
        }
    
    def _enhance_query_with_context(self, query: str, context: Dict = None) -> str:
        """Add domain specific context to the query"""
        if not context:
            return query
            
        context_str = ""
        if "state" in context:
            context_str += f" for {context['state']}"
        if "year" in context:
            context_str += f" in {context['year']}"
        if "crop_type" in context:
            context_str += f" regarding {context['crop_type']}"
            
        return f"{query} {context_str}".strip()
    
    def _extract_sources(self, source_docs: List) -> List[str]:
        """Extract and format source citations"""
        sources = []
        for doc in source_docs:
            if hasattr(doc, "metadata") and "source" in doc.metadata:
                sources.append(doc.metadata["source"])
        return list(set(sources))  # Remove duplicates
    
    def _calculate_confidence(self, response: Dict) -> float:
        """Calculate confidence score based on source relevance"""
        # Implement confidence scoring based on source document relevance
        return 0.85  # Placeholder implementation

if __name__ == "__main__":
    from documentProcessor import DocumentProcessor
    from embedding_indexer import EmbeddingIndexer

    processor = DocumentProcessor("ecommerce_faq.txt")
    texts = processor.load_and_split()

    indexer = EmbeddingIndexer()
    vectorstore = indexer.create_vectorstore(texts)

    rag_chain = RAGChain(vectorstore)
    qa_chain = rag_chain.create_chain()

    query = "What is the capital of France?"
    result = qa_chain({"query": query})
    print(f"Answer: {result['result']}")