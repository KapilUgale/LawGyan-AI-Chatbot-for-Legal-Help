"""
RAG (Retrieval-Augmented Generation) System
Using FAISS for vector similarity search and HuggingFace embeddings
"""

import os
import pickle
import numpy as np
from typing import List, Tuple, Optional
from pathlib import Path

import faiss
from sentence_transformers import SentenceTransformer


class SimpleTextSplitter:
    """Simple text splitter without langchain dependencies"""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 100):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def split_text(self, text: str) -> List[str]:
        """Split text into chunks with overlap"""
        chunks = []
        
        # First try splitting by paragraphs
        paragraphs = text.split('\n\n')
        
        current_chunk = ""
        
        for para in paragraphs:
            if len(current_chunk) + len(para) < self.chunk_size:
                current_chunk += para + "\n\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = para + "\n\n"
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        # Add overlap between chunks
        overlapped_chunks = []
        for i, chunk in enumerate(chunks):
            if i > 0:
                # Add overlap from previous chunk
                prev_chunk_end = chunks[i-1][-self.chunk_overlap:]
                chunk = prev_chunk_end + "\n" + chunk
            overlapped_chunks.append(chunk)
        
        return overlapped_chunks


class RAGSystem:
    """
    RAG System for retrieving relevant legal documents
    Uses FAISS for vector similarity search
    """
    
    def __init__(
        self,
        embedding_model: str = "all-MiniLM-L6-v2",
        chunk_size: int = 500,
        chunk_overlap: int = 100
    ):
        """
        Initialize RAG system
        
        Args:
            embedding_model: HuggingFace model for embeddings
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
        """
        self.embedding_model = SentenceTransformer(embedding_model)
        self.embedding_dim = self.embedding_model.get_sentence_embedding_dimension()
        
        # Initialize text splitter (using simple splitter without dependencies)
        self.text_splitter = SimpleTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        
        # FAISS index
        self.index = None
        self.texts = []
        self.metadatas = []
        
        # Cache directory
        self.cache_dir = "rag_cache"
        Path(self.cache_dir).mkdir(exist_ok=True)
    
    def add_documents(self, documents: List[Tuple[str, str]]) -> int:
        """
        Add documents to RAG system
        
        Args:
            documents: List of (document_name, document_content) tuples
        
        Returns:
            Number of chunks added
        """
        print("📚 Processing documents for RAG...")
        all_chunks = []
        chunk_count = 0
        
        for doc_name, doc_content in documents:
            # Split document into chunks
            chunks = self.text_splitter.split_text(doc_content)
            
            for chunk in chunks:
                all_chunks.append({
                    'text': chunk,
                    'source': doc_name
                })
                chunk_count += 1
            
            print(f"  ✅ {doc_name}: {len(chunks)} chunks")
        
        if not all_chunks:
            print("❌ No documents to process")
            return 0
        
        # Extract texts and metadata
        texts = [chunk['text'] for chunk in all_chunks]
        self.texts = texts
        self.metadatas = [{'source': chunk['source']} for chunk in all_chunks]
        
        # Generate embeddings
        print(f"🧠 Generating embeddings for {len(texts)} chunks...")
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        
        # Create FAISS index
        embeddings = np.array(embeddings).astype('float32')
        faiss.normalize_L2(embeddings)
        
        self.index = faiss.IndexFlatIP(self.embedding_dim)
        self.index.add(embeddings)
        
        print(f"✅ RAG system ready with {len(texts)} chunks")
        return chunk_count
    
    def retrieve(self, query: str, top_k: int = 5) -> List[dict]:
        """
        Retrieve relevant chunks for a query
        
        Args:
            query: User query
            top_k: Number of top results to return
        
        Returns:
            List of relevant chunks with scores
        """
        if self.index is None:
            print("⚠️  RAG index not initialized")
            return []
        
        # Encode query
        query_embedding = self.embedding_model.encode([query])
        query_embedding = np.array(query_embedding).astype('float32')
        faiss.normalize_L2(query_embedding)
        
        # Search
        scores, indices = self.index.search(query_embedding, min(top_k, len(self.texts)))
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0:  # Valid index
                results.append({
                    'text': self.texts[idx],
                    'score': float(score),
                    'source': self.metadatas[idx]['source']
                })
        
        return results
    
    def retrieve_context(self, query: str, top_k: int = 5) -> str:
        """
        Retrieve and format context for LLM
        
        Args:
            query: User query
            top_k: Number of top results
        
        Returns:
            Formatted context string
        """
        results = self.retrieve(query, top_k)
        
        if not results:
            return "No relevant legal documents found."
        
        context = "**Retrieved Legal References:**\n\n"
        
        for i, result in enumerate(results, 1):
            context += f"**Source {i} ({result['source']}) - Relevance Score: {result['score']:.2f}**\n"
            context += f"{result['text'][:500]}...\n\n"
        
        return context
    
    def save_index(self, filepath: str = None):
        """Save FAISS index to disk"""
        if filepath is None:
            filepath = os.path.join(self.cache_dir, "faiss_index.bin")
        
        if self.index is None:
            print("⚠️  No index to save")
            return
        
        try:
            # Save FAISS index
            faiss.write_index(self.index, filepath)
            
            # Save metadata
            metadata_file = filepath.replace('.bin', '_metadata.pkl')
            with open(metadata_file, 'wb') as f:
                pickle.dump({
                    'texts': self.texts,
                    'metadatas': self.metadatas
                }, f)
            
            print(f"✅ RAG index saved to {filepath}")
        except Exception as e:
            print(f"❌ Error saving RAG index: {e}")
    
    def load_index(self, filepath: str = None):
        """Load FAISS index from disk"""
        if filepath is None:
            filepath = os.path.join(self.cache_dir, "faiss_index.bin")
        
        if not os.path.exists(filepath):
            print(f"⚠️  Index file not found: {filepath}")
            return False
        
        try:
            # Load FAISS index
            self.index = faiss.read_index(filepath)
            
            # Load metadata
            metadata_file = filepath.replace('.bin', '_metadata.pkl')
            with open(metadata_file, 'rb') as f:
                data = pickle.load(f)
                self.texts = data['texts']
                self.metadatas = data['metadatas']
            
            print(f"✅ RAG index loaded from {filepath}")
            return True
        except Exception as e:
            print(f"❌ Error loading RAG index: {e}")
            return False


class RAGChain:
    """
    Complete RAG chain combining retrieval and generation
    """
    
    def __init__(self, rag_system: RAGSystem):
        self.rag = rag_system
    
    def process_query(self, query: str, top_k: int = 5) -> dict:
        """
        Process query through RAG pipeline
        
        Args:
            query: User query
            top_k: Number of relevant chunks to retrieve
        
        Returns:
            Dictionary with question, context, and retrieved docs
        """
        # Retrieve context
        context = self.rag.retrieve_context(query, top_k)
        retrieved_docs = self.rag.retrieve(query, top_k)
        
        return {
            'question': query,
            'context': context,
            'retrieved_docs': retrieved_docs,
            'num_results': len(retrieved_docs)
        }


def initialize_rag_system(documents_list: List[Tuple[str, str]]) -> RAGSystem:
    """
    Initialize RAG system with documents
    
    Args:
        documents_list: List of (name, content) tuples
    
    Returns:
        Initialized RAGSystem
    """
    print("\n🚀 Initializing RAG System...\n")
    
    rag_system = RAGSystem()
    
    # Add documents
    rag_system.add_documents(documents_list)
    
    # Save index for future use
    rag_system.save_index()
    
    return rag_system
