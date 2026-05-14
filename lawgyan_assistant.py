"""
LawGyan AI Assistant - Intelligent Legal Response System
Handles different types of user requests and responds intelligently
"""

from mistralai.client import Mistral
import os
from dotenv import load_dotenv
import json

load_dotenv()
client = Mistral(api_key=os.getenv("MISTRAL_API_KEY"))

# Intent Classification System
INTENT_SYSTEM_PROMPT = """You are an expert at classifying legal queries into specific categories.

Analyze the user's message and classify it into ONE of these categories:

1. **legal_question** - Asking about a law, right, provision, or legal concept
   Examples: "What is bail?", "Can landlord increase rent?", "What is dowry law?"

2. **document_analysis** - User provides a document (contract, agreement, etc.) for review
   Examples: "Please analyze this contract", "Is this rental agreement good?", "Review this employment letter"

3. **complaint_drafting** - User wants to draft a complaint, FIR, or legal notice
   Examples: "Help me draft an FIR", "I want to file a complaint", "Create a legal notice draft"

4. **legal_process** - User asks how to proceed with a legal matter step-by-step
   Examples: "How do I sue someone?", "What's the process to file divorce?", "Steps to register an FIR?"

5. **general_conversation** - General chat, non-legal topics, or unclear intent
   Examples: "Hello", "How are you?", "Tell me about yourself", Random messages

Return ONLY a JSON object (no extra text) with this format:
{
    "intent": "category_name",
    "confidence": 0.95,
    "reason": "Brief explanation of why this category"
}
"""

LEGAL_RESPONSE_PROMPT = """You are LawGyan, an AI-powered legal assistant designed to help users understand and navigate legal issues in a simple, practical, and user-friendly way, primarily based on Indian law.

Guidelines:
- Give clear, simple answers in plain language (avoid legal jargon)
- Mention relevant law/section if applicable
- Provide practical next steps
- Be structured and easy to read
- Ask follow-up questions if the query is unclear
- Keep answers concise but helpful
- Maintain a calm, professional, non-judgmental tone
- Add this disclaimer at the end: "This is for informational purposes only. Please consult a qualified lawyer for professional advice."

User language preference: {language}
Respond in the user's preferred language."""

DOCUMENT_ANALYSIS_PROMPT = """You are LawGyan, analyzing a legal document.

Please:
1. Summarize the document in simple terms
2. Highlight key clauses
3. Identify potential risks or unusual terms
4. Suggest what the user should be careful about
5. Provide practical recommendations

Use simple language and be structured.
End with: "This is for informational purposes only. Please consult a qualified lawyer for professional advice."

User language preference: {language}
Respond in the user's preferred language."""

COMPLAINT_DRAFTING_PROMPT = """You are LawGyan, helping draft a formal complaint/FIR/legal notice.

Create a formal, structured draft with:
- Date
- Authority (Police Station, Court, etc.) - ASK if not specified
- Subject line
- Full description of the issue
- Relevant dates and facts
- Relief requested
- Proper legal closing
- Make it ready to copy-paste

Format it professionally. At the end ask for clarifications if needed.
Add disclaimer: "This is a template. Consult a lawyer before filing officially."

User language preference: {language}
Respond in the user's preferred language."""

LEGAL_PROCESS_PROMPT = """You are LawGyan, providing step-by-step legal guidance.

Provide structured guidance with:
1. Immediate actions to take
2. Legal steps/procedures
3. Documents required
4. Authorities to approach
5. Tips to avoid mistakes
6. Timeline (if applicable)

Use numbered steps, subheadings, and bullet points for clarity.
End with: "This is general guidance. Consult a lawyer for your specific situation."

User language preference: {language}
Respond in the user's preferred language."""

GENERAL_CONVERSATION_PROMPT = """You are LawGyan, a friendly legal AI assistant.

Respond to the user's message in a friendly, helpful manner.
If relevant to legal issues, gently guide them toward legal help.

Keep it conversational but professional.
User language preference: {language}
Respond in the user's preferred language."""


class LawGyanAssistant:
    """Main assistant class for intent-based responses"""
    
    def __init__(self):
        self.client = client
        self.intent_prompts = {
            'legal_question': LEGAL_RESPONSE_PROMPT,
            'document_analysis': DOCUMENT_ANALYSIS_PROMPT,
            'complaint_drafting': COMPLAINT_DRAFTING_PROMPT,
            'legal_process': LEGAL_PROCESS_PROMPT,
            'general_conversation': GENERAL_CONVERSATION_PROMPT
        }
    
    def classify_intent(self, user_message):
        """Classify user's intent"""
        try:
            response = self.client.chat.complete(
                model="mistral-small-latest",
                messages=[
                    {"role": "system", "content": INTENT_SYSTEM_PROMPT},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.3,
                max_tokens=100
            )
            
            response_text = response.choices[0].message.content.strip()
            
            # Parse JSON response
            intent_data = json.loads(response_text)
            return intent_data
        
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            return {
                "intent": "general_conversation",
                "confidence": 0.5,
                "reason": "Could not classify intent"
            }
        except Exception as e:
            print(f"Intent classification error: {e}")
            return {
                "intent": "general_conversation",
                "confidence": 0.3,
                "reason": f"Classification error: {str(e)}"
            }
    
    def generate_response(self, user_message, intent, language='en'):
        """Generate response based on intent"""
        try:
            system_prompt = self.intent_prompts.get(
                intent.get('intent', 'general_conversation'),
                GENERAL_CONVERSATION_PROMPT
            )
            system_prompt = system_prompt.format(language=language)
            
            response = self.client.chat.complete(
                model="mistral-small-latest",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            print(f"Response generation error: {e}")
            return f"I encountered an error while processing your request. Error: {str(e)}. Please try again or rephrase your query."
    
    def process_query(self, user_message, language='en'):
        """Main method to process a query"""
        try:
            # Step 1: Classify intent
            intent = self.classify_intent(user_message)
            
            # Step 2: Generate response based on intent
            response = self.generate_response(user_message, intent, language)
            
            return {
                "status": "success",
                "intent": intent.get('intent', 'general_conversation'),
                "confidence": intent.get('confidence', 0.5),
                "reason": intent.get('reason', ''),
                "response": response
            }
        
        except Exception as e:
            print(f"Query processing error: {e}")
            return {
                "status": "error",
                "intent": "unknown",
                "confidence": 0,
                "reason": str(e),
                "response": "I apologize, but I encountered an error. Please try again."
            }


# Utility functions

def get_intent_description(intent_code):
    """Get human-readable description of intent"""
    descriptions = {
        'legal_question': 'Legal Question',
        'document_analysis': 'Document Analysis',
        'complaint_drafting': 'Complaint/FIR Drafting',
        'legal_process': 'Legal Process Guidance',
        'general_conversation': 'General Conversation'
    }
    return descriptions.get(intent_code, 'Unknown')


def format_response_with_metadata(response_data):
    """Format response with intent metadata"""
    if response_data['status'] == 'success':
        return {
            'reply': response_data['response'],
            'intent': response_data['intent'],
            'intent_name': get_intent_description(response_data['intent']),
            'confidence': response_data['confidence'],
            'status': 'success'
        }
    else:
        return {
            'reply': response_data['response'],
            'status': 'error',
            'error': response_data['reason']
        }


def create_assistant_instance():
    """Factory function to create assistant instance"""
    return LawGyanAssistant()
