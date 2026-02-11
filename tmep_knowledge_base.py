"""
TMEP Knowledge Base Module
Creates a searchable vector database of TMEP guidelines for accurate citation retrieval.
"""

import os
import re
from typing import List, Dict, Optional
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

from langchain_core.documents import Document
import chromadb
from chromadb.config import Settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

class TMEPKnowledgeBase:
    """Manages TMEP guidelines in a searchable vector database."""
    
    def __init__(self, persist_directory: str = "./tmep_db", api_key: Optional[str] = None):
        self.persist_directory = persist_directory
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        self.vectorstore = None
        self.citation_pattern = re.compile(r'§\s*(\d+\.\d+(?:\.\d+)?(?:\([a-z]+\))?)')
    
    def extract_citations_from_text(self, text: str) -> List[str]:
        """Extract TMEP section citations from text."""
        citations = self.citation_pattern.findall(text)
        return list(set(citations))
    
    def create_documents_from_text(self, text: str, source: str = "tmep") -> List[Document]:
        """Create Document objects from text with metadata."""
        # Split text into chunks
        chunks = self.text_splitter.split_text(text)
        
        documents = []
        for i, chunk in enumerate(chunks):
            # Extract citations from this chunk
            citations = self.extract_citations_from_text(chunk)
            
            metadata = {
                "source": source,
                "chunk_index": i,
                "citations": ",".join(citations) if citations else None
            }
            documents.append(Document(page_content=chunk, metadata=metadata))
        
        return documents
    
    def build_knowledge_base(self, tmep_text: str, collection_name: str = "tmep_guidelines"):
        """Build the vector database from TMEP text."""
        logger.info("Building TMEP knowledge base...")
        
        documents = self.create_documents_from_text(tmep_text, source="tmep")
        logger.info(f"Created {len(documents)} document chunks")
        
        # Create vector store
        self.vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            persist_directory=self.persist_directory,
            collection_name=collection_name
        )
        
        logger.info(f"Knowledge base created with {len(documents)} chunks")
    
    def load_knowledge_base(self, collection_name: str = "tmep_guidelines"):
        """Load existing knowledge base."""
        if os.path.exists(self.persist_directory):
            self.vectorstore = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings,
                collection_name=collection_name
            )
            logger.info("Loaded existing knowledge base")
        else:
            logger.warning("Knowledge base not found. Please build it first.")
    
    def search_relevant_sections(self, query: str, k: int = 5) -> List[Dict]:
        """Search for relevant TMEP sections based on query."""
        if not self.vectorstore:
            raise ValueError("Knowledge base not loaded. Please build or load it first.")
        
        results = self.vectorstore.similarity_search_with_score(query, k=k)
        
        formatted_results = []
        for doc, score in results:
            citations = doc.metadata.get("citations", "").split(",") if doc.metadata.get("citations") else []
            formatted_results.append({
                "content": doc.page_content,
                "citations": [c for c in citations if c],
                "score": float(score),
                "metadata": doc.metadata
            })
        
        return formatted_results
    
    def get_citation_context(self, citation: str, k: int = 3) -> List[Dict]:
        """Get context for a specific TMEP citation."""
        # Search for the citation number
        query = f"section {citation} TMEP"
        return self.search_relevant_sections(query, k=k)
    
    def validate_citation(self, citation: str) -> bool:
        """Validate if a citation exists in the knowledge base."""
        results = self.get_citation_context(citation, k=1)
        if not results:
            return False
        
        # Check if citation appears in the results
        for result in results:
            if citation in result.get("citations", []):
                return True
            # Also check if citation pattern appears in content
            if re.search(rf'§\s*{re.escape(citation)}', result["content"]):
                return True
        
        return False
