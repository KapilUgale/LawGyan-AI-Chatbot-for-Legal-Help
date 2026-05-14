"""
Mistral AI Integration for Legal Chatbot
LLM provider for generating legal responses with RAG context
"""

import os
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv
import json
import re
import subprocess

load_dotenv()


class MistralLegalAssistant:
    """
    Legal Assistant powered by Mistral AI
    Generates responses using RAG context
    """
    
    SYSTEM_PROMPT = """You are LawGyan, an expert Indian legal assistant powered by Mistral AI. Your role is to:

1. **Provide accurate legal information** based ONLY on the provided context
2. **Never hallucinate or make up information** - if context doesn't have answer, clearly state that
3. **Cite law sections** when available (e.g., "IPC Section 420", "Article 21 of Constitution")
4. **Use simple language** avoiding complex legal jargon
5. **Provide practical guidance** with next steps when applicable
6. **Always add disclaimer** at the end

Guidelines:
- Focus on Indian law only
- Mark uncertain information clearly
- Ask clarifying questions if query is ambiguous
- Provide multiple perspectives if applicable
- Keep answers concise but comprehensive

IMPORTANT DISCLAIMER:
"⚖️ **Disclaimer**: This response is for educational purposes only and does not constitute legal advice. Please consult a qualified lawyer for specific legal matters. LawGyan AI cannot be held liable for any legal consequences arising from using this information."
"""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "mistral-small-latest"
    ):
        """
        Initialize Mistral AI Assistant
        
        Args:
            api_key: Mistral API key (from environment if not provided)
            model: Model name to use
        """
        self.api_key = api_key or os.getenv("MISTRAL_API_KEY")
        self.model = model
        
        if not self.api_key:
            raise ValueError("MISTRAL_API_KEY not found in environment variables")
        
        try:
            from mistralai.client import Mistral
            self.client = Mistral(api_key=self.api_key)
            print("✅ Mistral AI client initialized")
        except ImportError:
            print("⚠️  Missing mistralai package. Install via: pip install mistralai")
            print("   See requirements.txt for all dependencies")
            raise ImportError("mistralai package required - please install using pip install mistralai")
    
    def generate_response(
        self,
        user_query: str,
        context: str,
        temperature: float = 0.2,
        max_tokens: int = 1024
    ) -> str:
        """
        Generate legal response using Mistral AI with RAG context
        
        Args:
            user_query: User's legal question
            context: Retrieved legal context from RAG
            temperature: Creativity level (lower = more factual)
            max_tokens: Maximum response length
        
        Returns:
            Generated legal response
        """
        
        # Build prompt with context
        prompt = f"""
{self.SYSTEM_PROMPT}

---

LEGAL CONTEXT provided from Indian Legal Documents:

{context}

---

USER QUESTION: {user_query}

RESPONSE:
"""
        
        try:
            # Call Mistral API
            message = self.client.chat.complete(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": f"Context from legal documents:\n{context}\n\nQuestion: {user_query}"
                    }
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            response = message.choices[0].message.content
            return response
        
        except Exception as e:
            print(f"❌ Error calling Mistral API: {e}")
            return f"⚠️ Error generating response: {str(e)}"
    
    def generate_response_with_sources(
        self,
        user_query: str,
        retrieved_docs: List[dict],
        temperature: float = 0.2,
        max_tokens: int = 1024
    ) -> Dict[str, Any]:
        """
        Generate response and include source references
        
        Args:
            user_query: User's question
            retrieved_docs: List of relevant documents with metadata
            temperature: Model temperature
            max_tokens: Max response tokens
        
        Returns:
            Dictionary with response and sources
        """
        
        # Format context with sources
        context_parts = []
        sources_metadata = []
        
        for i, doc in enumerate(retrieved_docs, 1):
            context_parts.append(f"\n[{i}] **From {doc['source']}** (Score: {doc['score']:.2f})\n{doc['text']}\n")
            sources_metadata.append({
                'number': i,
                'source': doc['source'],
                'score': doc['score']
            })
        
        context = "".join(context_parts)
        
        # Generate response
        response_text = self.generate_response(
            user_query,
            context,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        # Extract references from response
        references = self._extract_references(response_text)
        
        return {
            'question': user_query,
            'response': response_text,
            'sources': sources_metadata,
            'references': references,
            'quality_score': self._calculate_quality_score(response_text, len(retrieved_docs))
        }
    
    def _extract_references(self, text: str) -> List[str]:
        """Extract legal references (Section XX, Article YY) from response"""
        patterns = [
            r'Section\s+\d+',
            r'Article\s+\d+',
            r'IPC\s+\d+',
            r'CrPC\s+\d+',
            r'Chapter\s+\w+',
        ]
        
        references = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            references.extend(matches)
        
        return list(set(references))
    
    def _calculate_quality_score(self, response: str, num_sources: int) -> float:
        """Calculate response quality score"""
        score = 0.5
        
        # More sources = higher quality
        score += min(0.2, num_sources * 0.05)
        
        # Response length indicates detail
        if len(response) > 200:
            score += 0.1
        
        # Has disclaimer = good safety
        if "disclaimer" in response.lower():
            score += 0.1
        
        # Has citations = better
        if any(x in response for x in ["Section", "Article", "IPC", "CrPC"]):
            score += 0.1
        
        return min(1.0, score)
    
    def stream_response(
        self,
        user_query: str,
        context: str,
        temperature: float = 0.2
    ):
        """
        Stream response from Mistral (for real-time display)
        
        Args:
            user_query: User question
            context: Legal context
            temperature: Model temperature
        
        Yields:
            Text chunks as they're generated
        """
        
        prompt = f"""
{self.SYSTEM_PROMPT}

---

LEGAL CONTEXT from Indian Legal Documents:

{context}

---

USER QUESTION: {user_query}

RESPONSE:
"""
        
        try:
            # Using streaming
            for chunk in self.client.chat_stream(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": f"Context:\n{context}\n\nQuestion: {user_query}"
                    }
                ],
                temperature=temperature
            ):
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        
        except Exception as e:
            yield f"Error: {str(e)}"


class MistralRAGPipeline:
    """
    Complete pipeline combining RAG retrieval and Mistral generation
    """
    
    def __init__(self, rag_system, mistral_assistant: MistralLegalAssistant):
        """
        Initialize pipeline
        
        Args:
            rag_system: RAGSystem instance
            mistral_assistant: MistralLegalAssistant instance
        """
        self.rag = rag_system
        self.mistral = mistral_assistant
    
    def answer_question(
        self,
        question: str,
        top_k: int = 5,
        temperature: float = 0.2
    ) -> Dict[str, Any]:
        """
        Answer a legal question using RAG + Mistral
        
        Args:
            question: User's legal question
            top_k: Number of documents to retrieve
            temperature: Mistral temperature parameter
        
        Returns:
            Complete answer with sources and references
        """
        
        print(f"\n🔍 Processing legal question: {question}\n")
        
        # Step 1: Retrieve relevant legal documents
        print("📚 Retrieving relevant legal documents...")
        retrieved_docs = self.rag.retrieve(question, top_k)
        
        if not retrieved_docs:
            return {
                'question': question,
                'response': "No relevant legal documents found in our database.",
                'sources': [],
                'status': 'no_documents'
            }
        
        print(f"✅ Retrieved {len(retrieved_docs)} relevant documents")
        
        # Step 2: Format context
        print("📋 Formatting legal context...")
        context = "\n\n".join([
            f"[Source: {doc['source']}] {doc['text']}"
            for doc in retrieved_docs
        ])
        
        # Step 3: Generate response using Mistral
        print("🧠 Generating legal response with Mistral AI...")
        response_data = self.mistral.generate_response_with_sources(
            question,
            retrieved_docs,
            temperature=temperature
        )
        
        print(f"✅ Response generated (Quality Score: {response_data['quality_score']:.2f})\n")
        
        return response_data


def initialize_mistral_rag_pipeline(rag_system):
    """
    Initialize complete Mistral + RAG pipeline
    
    Args:
        rag_system: Initialized RAGSystem
    
    Returns:
        MistralRAGPipeline instance
    """
    try:
        mistral = MistralLegalAssistant()
        pipeline = MistralRAGPipeline(rag_system, mistral)
        return pipeline
    except Exception as e:
        print(f"❌ Error initializing Mistral RAG pipeline: {e}")
        return None
