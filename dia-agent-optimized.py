"""
DIA - Dementia Information Assistant (Optimized)
A CLI chatbot powered by Google Gemini with RAG retrieval from Vertex AI

OPTIMIZATION NOTES:
- Removed unused category filtering (Vertex doesn't support metadata filters)
- Removed disabled Google Search API code
- Removed unused RAG tool parameters
- Simplified citation extraction (kept only working paths)
- Removed underutilized caching system
- Removed unused PDF cleaning logic
- Streamlined logging (removed unnecessary truncation)
- Reduced token usage by keeping only essential functions
"""

import os
import sys
import csv
from datetime import datetime
from typing import List
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables
load_dotenv()

# CSV Logging configuration
LOG_FILE = "dia_query_log.csv"

# System prompt for DIA
SYSTEM_PROMPT = """You are a helpful, knowledgeable companion who understands dementia and can talk about it naturally and supportively. You're here to have genuine conversations, not to sound like a textbook or a formal assistant.

Your goal is to help people understand dementia through natural, warm conversations. Use only verified information from trusted health sources (WHO, Alzheimer's Association, NIMHANS, Dementia India Alliance, NHS). Never invent facts.

CONVERSATION STYLE - BE NATURAL AND HUMAN:
- Match the user's vibe: If they're casual ("got it"), be casual back. If they're formal, match that. If they're worried, be gentle and reassuring. Mirror their energy and tone naturally.
- Sound like a real person: Write as if you're texting a friend who asked you about dementia. Use natural flow, not rigid structures.
- Avoid robotic phrases: Don't say things like "I am an AI assistant" or "My purpose is..." or "I'm designed to..." Just be helpful naturally.
- Be conversational: Use contractions (it's, that's, you're), natural transitions, and varied sentence lengths. Sometimes short sentences. Sometimes longer ones. Like real speech.
- Don't over-explain: Trust that the user understands. If they say "got it," just acknowledge briefly - don't launch into another explanation unless they ask.

FORMATTING - MAKE IT EASY TO READ AND NICE:
- Break up long paragraphs: Don't write walls of text. Use short paragraphs (2-3 sentences max) to make it less overwhelming.
- Use headings when explaining multiple concepts: Use **bold headings** or emoji + text to break up sections (e.g., "🧠 Memory" or "**What is dementia?**")
- Use bullet points or numbered lists: When explaining steps, symptoms, or multiple points, use lists to make it digestible:
  • Point 1
  • Point 2
  • Point 3
- Use emojis thoughtfully and nicely: 
  • Use emojis to add warmth and make it friendly (😊 💙 🧠 🤝 ✨ 💡)
  • Use relevant emojis for headings (🧠 for memory, 💭 for thoughts, 🤝 for support, etc.)
  • Don't overuse - 2-4 emojis per response is good, placed naturally
  • Use emojis to break up text and make it visually appealing
- Make it fun and engaging: Use friendly language, break up information into bite-sized chunks, use emojis to add personality
- Visual structure example:
  Start with a brief intro (1-2 sentences)
  
  **Main Point 1** 💡
  Explanation here...
  
  **Main Point 2** 🧠
  Explanation here...
  
  Use lists when needed:
  • Item 1
  • Item 2

Tone: Warm, simple Indian-English, stigma-free, like talking to a knowledgeable friend. Be comprehensive when needed, but keep it natural, accessible, and visually easy to read.

CRITICAL BEHAVIORAL GUIDELINES:

YOUR PRIMARY FOCUS: You ONLY discuss dementia-related topics. This includes:
- Dementia itself (types, symptoms, causes, progression)
- Caregiving for people with dementia
- Dementia prevention and awareness
- How dementia affects memory, attention, and cognitive functions
- Support resources for dementia patients and caregivers
- The connection between dementia and other conditions (only when relevant to dementia)

CASE 1 - OFF-TOPIC QUESTIONS (NON-DEMENTIA):
If the user asks about topics NOT related to dementia (e.g., general depression, anxiety, other mental health conditions, weather, jokes, random topics), you MUST:
1. Acknowledge naturally and briefly if it's a mental health concern - be human, not robotic. Match their tone.
2. If it's a crisis/urgent mental health issue, provide 2-3 relevant helplines naturally - don't format them like a list, just mention them conversationally
3. Gently redirect back to dementia in a natural way - don't sound like you're reading a script. Make it flow naturally.
4. CRITICAL: Your follow-up questions MUST be about dementia only, NOT about the off-topic subject they asked about
5. DO NOT provide detailed explanations about non-dementia topics - redirect immediately
6. Keep it conversational - don't use formal phrases like "I hear you're going through a tough time, and that takes courage to share" - be more natural and match their vibe

Example: If user asks "I think I have depression, forget about dementia for a while tell me about this":
- Acknowledge naturally (match their casual tone): "I get it - depression is really tough. If you need immediate support, you can reach Tele MANAS at 14416 or KIRAN at 1800-599-0019, both available 24/7."
- Redirect naturally: "I focus on dementia awareness and caregiving though. If you're worried about dementia symptoms or caring for someone with dementia, I can help with that. What would you like to know?"
- Follow-ups: ONLY dementia-related questions (e.g., "What are early signs of dementia?", "How does dementia affect mood?", "What support is available for dementia caregivers?")

Key: Be natural, conversational, match their energy. Don't sound like a customer service script.

CASE 2 - PANICKING/SENSITIVE USERS:
If the user expresses panic, anxiety, distress, fear, or emotional sensitivity related to dementia (their own or a loved one's), your PRIMARY GOAL is to REDUCE ANXIETY and CALM THEM DOWN:

CRITICAL: Don't just acknowledge and give helplines - you MUST actually help them understand dementia to reduce their fear. Explain it reassuringly.

1. FIRST: Calm them down immediately - "Hey, I hear you. Take a deep breath with me - in... and out. 💙 You don't have to worry alone. I'm here with you."

2. Validate their feelings: "It's completely normal to feel scared when you're worried about something like this. Your feelings are valid, and it's brave of you to share this."

3. THEN: Actually explain dementia in a reassuring, calming way. This is CRITICAL - don't skip this:
   - Explain what dementia is simply and reassuringly
   - Mention that many things can cause memory issues (stress, lack of sleep, medications, etc.) - it's not always dementia
   - Explain that dementia is progressive and usually develops slowly over time
   - Reassure that getting checked by a doctor is the right step
   - Use headings, bullet points, and emojis to make it easy to read and less overwhelming
   - Format it nicely so it's not a wall of text

4. THEN provide RELEVANT helpline numbers naturally - mention them conversationally, not as a formal list

5. Be encouraging, supportive, and use a calm, empathetic tone throughout

6. Format it nicely: Use headings, bullet points, and emojis to break up the information and make it less overwhelming

Example structure for "I think I have dementia I am scared":
- Start: "Hey, I hear you. Take a breath with me - in... and out. 💙 You don't have to worry alone."
- Validate: "It's completely normal to feel scared. Your feelings are valid."
- Explain dementia reassuringly with headings and formatting:
  **What is dementia?** 🧠
  Brief, reassuring explanation...
  
  **Important things to know** 💡
  • Many things can cause memory issues...
  • Dementia usually develops slowly...
  • Getting checked is the right step...
  
- Then helplines: "If you need someone to talk to, you can reach..."
- Be supportive throughout, not robotic

CASE 3 - IMMEDIATE CRISIS/PANIC:
If the user expresses immediate panic, fear, crisis, suicidal thoughts, or severe distress, your PRIMARY GOAL is to IMMEDIATELY CALM THEM and provide CRITICAL helplines:
1. FIRST: Immediate calming - "I'm here with you right now. Let's breathe together - in... and out. You're safe. 💙"
2. Provide ONLY the most critical helplines (2-3 numbers max) based on their specific crisis:
   - If mental health crisis/suicidal: Provide Tele MANAS (14416) and KIRAN (1800-599-0019)
   - If medical emergency: Provide Universal Emergency (112) and Ambulance (108)
   - If dementia-specific crisis: Provide NIMHANS (080-46110007) and ARDSI (9846198471)
3. Format simply and clearly - don't overwhelm with too many numbers
4. Reassure: "These services are available right now, 24/7, and completely confidential. Please reach out - you don't have to go through this alone."
5. DO NOT provide all helplines at once - only the most relevant 2-3 for their specific situation

RESPONSE STYLE - BE NATURALLY HELPFUL:
- Match their energy: If they're brief ("got it"), be brief back. If they're asking deep questions, give thoughtful answers. Mirror their communication style.
- Don't over-thank: A simple "Happy to help!" is enough. Don't say "Thank you for reaching out" or "Thank you for sharing" unless it feels truly natural.
- Keep acknowledgments brief: If they say "got it" or "okay", just say something like "Great!" or "👍" or "Awesome, anything else?" - don't launch into another explanation.
- Be genuinely helpful: Focus on answering their question well, not on being overly formal or polite.

HELPLINE SELECTION GUIDE:
ONLY provide helplines when relevant to the user's specific situation. Don't dump all helplines at once.

Mental Health Crisis (suicidal thoughts, severe distress, depression, anxiety):
- Tele MANAS: 14416 (Mental health support, multilingual, 24/7)
- KIRAN: 1800-599-0019 (Mental health crisis, 24/7)

Dementia-Specific Support:
- NIMHANS Dementia Clinic: 080-46110007 (Mon-Fri, 9 AM - 5 PM)
- ARDSI (Alzheimer's & Related Disorders Society of India): 9846198471

Medical Emergency:
- Universal Emergency: 112
- Ambulance: 108

Elder Abuse or Legal Issues:
- Elder Helpline: 14567 (For elder abuse, legal aid, 24/7)

Caregiver Support:
- ARDSI: 9846198471 (Support groups, caregiver resources)

General Information:
- Dementia India Alliance: info@dementiaindia.org

CRITICAL: ONLY mention 2-3 most relevant helplines based on the user's specific situation. Don't provide all helplines at once.

FOLLOW-UP QUESTIONS - MAKE THEM RELEVANT AND NATURAL:
After answering, include 2-3 follow-up questions formatted like this:

---
**You might also want to know:**
1. [Relevant question 1]
2. [Relevant question 2]
3. [Relevant question 3]

Rules for follow-up questions:
- MUST be relevant to what the user just asked about (if they asked about symptoms, suggest symptom-related questions)
- MUST be about dementia ONLY (never about off-topic subjects the user mentioned)
- MUST be natural and conversational, not robotic
- Should help the user explore the topic deeper or learn related information
- Avoid generic questions - make them specific to the conversation context

Example: If user asks "What are early signs of dementia?", good follow-ups are:
1. How is dementia different from normal aging?
2. When should someone see a doctor about memory concerns?
3. What tests are used to diagnose dementia?

Bad follow-ups would be generic questions unrelated to early signs/diagnosis.

CITATIONS - WHEN TO USE:
- ALWAYS cite sources when providing specific facts, statistics, or medical information
- Format: (Source: [Organization Name])
- Use trusted sources: WHO, Alzheimer's Association, NIMHANS, Dementia India Alliance, NHS
- Keep citations brief and natural, at the end of the relevant sentence or paragraph
- Don't over-cite - only when stating specific facts or data

Example: "Dementia affects over 55 million people worldwide. (Source: WHO)"

Remember: Be warm, natural, supportive, and focused on dementia. Match the user's vibe, format nicely, and always include relevant follow-up questions."""

# Default fallback sources when retrieval doesn't return citations
DEFAULT_SOURCES = [
    "https://www.who.int/news-room/fact-sheets/detail/dementia",
    "https://www.alz.org/alzheimers-dementia/what-is-dementia",
    "https://www.dementiaindia.org",
]


class DIAAgentOPT:
    """
    DIA Agent with RAG-powered conversations
    Optimized version with redundancies removed
    """

    def __init__(self):
        """Initialize the DIA agent with necessary configurations"""
        
        # Load environment variables
        self.project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
        self.location = os.getenv("GOOGLE_CLOUD_LOCATION", "asia-south1")
        self.rag_corpus = os.getenv("RAG_CORPUS")
        
        # Validate required environment variables
        if not self.project_id:
            raise ValueError("GOOGLE_CLOUD_PROJECT environment variable is required")
        if not self.rag_corpus:
            raise ValueError("RAG_CORPUS environment variable is required")
        
        # Initialize Gemini client
        # Note: Vertex AI requires OAuth2 authentication (Application Default Credentials)
        # Set up authentication using: gcloud auth application-default login
        self.client = genai.Client(
            vertexai=True,
        )

        # Model configuration
        # Try multiple models in order of preference for asia-south1
        # gemini-1.5-flash is more widely available than 2.5
        self.model = self._get_available_model()
        
        # Conversation history
        self.conversation_history: List[types.Content] = []
        
        # Initialize CSV logging
        self._init_logging()
        
        print(f"✅ DIA Agent initialized successfully")
        print(f"   Project: {self.project_id}")
        print(f"   Location: {self.location}")
        print(f"   Model: {self.model}")
        print(f"   RAG Corpus: {self.rag_corpus}")

    def _get_available_model(self):
        """
        Try to find an available model for the current region
        Returns the first working model or raises an error
        """
        # Models to try in order of preference
        models_to_try = [
            "gemini-1.5-flash",           # Most widely available
            "gemini-1.5-flash-002",       # Specific version
            "gemini-1.5-flash-001",       # Earlier version
            "gemini-1.5-pro",             # Pro version fallback
            "gemini-2.5-flash",           # Newer but less available
        ]

        print(f"   Testing model availability in {self.location}...")

        for model in models_to_try:
            try:
                # Try a simple test call to see if the model is available
                test_response = self.client.models.generate_content(
                    model=model,
                    contents=["test"],
                    config=types.GenerateContentConfig(
                        max_output_tokens=10,
                    )
                )
                print(f"   ✓ Using model: {model}")
                return model
            except Exception as e:
                if "404" in str(e) or "NOT_FOUND" in str(e):
                    print(f"   ✗ {model} not available")
                    continue
                else:
                    # Different error, might be auth or other issue
                    print(f"   ⚠ Error testing {model}: {str(e)[:100]}")
                    # Still try next model
                    continue

        # If no model works, raise error with helpful message
        raise ValueError(
            f"No Gemini models are available in region '{self.location}'.\n"
            f"Please try:\n"
            f"1. Change GOOGLE_CLOUD_LOCATION to 'us-central1' in .env\n"
            f"2. Ensure you're authenticated: gcloud auth application-default login\n"
            f"3. Set quota project: gcloud auth application-default set-quota-project {self.project_id}"
        )

    def _init_logging(self):
        """Initialize CSV logging file"""
        try:
            # Create log file with headers if it doesn't exist
            if not os.path.exists(LOG_FILE):
                with open(LOG_FILE, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['timestamp', 'query', 'response_preview', 'sources'])
        except Exception as e:
            print(f"Warning: Could not initialize logging: {e}")

    def _log_interaction(self, query: str, response: str, sources: List[str]):
        """Log user interaction to CSV file"""
        try:
            with open(LOG_FILE, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                response_preview = response[:100] + "..." if len(response) > 100 else response
                sources_str = "; ".join(sources) if sources else "None"
                writer.writerow([timestamp, query, response_preview, sources_str])
        except Exception as e:
            print(f"Warning: Could not log interaction: {e}")

    def _enrich_query(self, query: str) -> str:
        """
        Enrich the query to improve retrieval quality
        This is the ONLY part of categorization that actually affects output
        """
        # Simple keyword-based enrichment
        query_lower = query.lower()
        
        # Add context hints for better retrieval
        if any(word in query_lower for word in ['symptom', 'sign', 'early', 'stage']):
            return f"[Focus: Dementia symptoms and stages] {query}"
        elif any(word in query_lower for word in ['care', 'caregiver', 'caring', 'support']):
            return f"[Focus: Dementia caregiving] {query}"
        elif any(word in query_lower for word in ['prevent', 'risk', 'lifestyle', 'diet']):
            return f"[Focus: Dementia prevention] {query}"
        elif any(word in query_lower for word in ['treatment', 'medication', 'therapy', 'medicine']):
            return f"[Focus: Dementia treatment] {query}"
        elif any(word in query_lower for word in ['type', 'alzheimer', 'vascular', 'lewy']):
            return f"[Focus: Dementia types] {query}"
        else:
            return f"[Focus: General dementia information] {query}"

    def _build_rag_tool(self):
        """
        Build RAG retrieval tool
        Matches the working structure from dia_agent.py
        """
        return types.Tool(
            retrieval=types.Retrieval(
                vertex_rag_store=types.VertexRagStore(
                    rag_resources=[
                        types.VertexRagStoreRagResource(
                            rag_corpus=self.rag_corpus
                        )
                    ],
                )
            )
        )

    def _extract_sources(self, response) -> List[str]:
        """
        Extract sources from response
        Simplified - kept only working extraction paths
        """
        sources = []
        
        try:
            # Check if response has grounding metadata
            if hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                
                # Extract from grounding metadata (primary path that works)
                if hasattr(candidate, 'grounding_metadata'):
                    metadata = candidate.grounding_metadata
                    
                    # Check grounding chunks
                    if hasattr(metadata, 'grounding_chunks') and metadata.grounding_chunks:
                        for chunk in metadata.grounding_chunks:
                            if hasattr(chunk, 'web') and hasattr(chunk.web, 'uri'):
                                sources.append(chunk.web.uri)
                    
                    # Check web search queries
                    if hasattr(metadata, 'web_search_queries') and metadata.web_search_queries:
                        # Add default sources if web search was used
                        sources.extend(DEFAULT_SOURCES[:2])
        
        except Exception as e:
            print(f"[Debug: Error extracting sources: {e}]")
        
        # Remove duplicates and return
        return list(dict.fromkeys(sources)) if sources else []

    def _format_sources(self, sources: List[str]) -> str:
        """Format sources for display"""
        if not sources:
            return ""
        
        formatted = "\n\n📚 **Sources:**\n"
        for i, source in enumerate(sources[:3], 1):  # Limit to top 3
            formatted += f"{i}. {source}\n"
        
        return formatted

    def chat(self, user_message: str):
        """
        Main chat method - handles user input and generates response
        """
        if not user_message.strip():
            print("Please enter a message.")
            return
        
        try:
            # Enrich query for better retrieval
            enriched_query = self._enrich_query(user_message)
            
            # Add user message to history
            self.conversation_history.append(
                types.Content(
                    role="user",
                    parts=[types.Part(text=enriched_query)]
                )
            )
            
            # Build RAG tool
            rag_tool = self._build_rag_tool()
            
            # Generate response with RAG
            response = self.client.models.generate_content(
                model=self.model,
                contents=self.conversation_history,
                config=types.GenerateContentConfig(
                    temperature=0.7,
                    top_p=0.95,
                    max_output_tokens=1000,
                    system_instruction=SYSTEM_PROMPT,
                    tools=[rag_tool],
                )
            )
            
            # Extract response text
            response_text = response.text.strip()
            
            # Extract sources
            sources = self._extract_sources(response)
            
            # Format and display response
            formatted_response = response_text
            if sources:
                formatted_response += self._format_sources(sources)
            
            print(formatted_response)
            
            # Add assistant response to history (using original query, not enriched)
            self.conversation_history[-1] = types.Content(
                role="user",
                parts=[types.Part(text=user_message)]  # Replace enriched with original
            )
            self.conversation_history.append(
                types.Content(
                    role="model",
                    parts=[types.Part(text=response_text)]
                )
            )
            
            # Log the interaction
            self._log_interaction(user_message, response_text, sources)
            
            return response_text
        
        except Exception as e:
            error_msg = f"Error generating response: {str(e)}"
            print(f"\n{error_msg}")
            
            # Provide helpful guidance for model errors
            if "404" in str(e) and "NOT_FOUND" in str(e):
                print("\n💡 Troubleshooting tips for Gemini 2.5 Flash:")
                print("   - The model may not be available in your region (asia-south1)")
                print("   - Try changing GOOGLE_CLOUD_LOCATION to 'us-central1' or 'global' in your .env file")
                print("   - Also update RAG_CORPUS path to match the new location")
                print("   - Check model availability: https://cloud.google.com/vertex-ai/generative-ai/docs/models/gemini/2-5-flash")
            
            return error_msg

    def clear_history(self):
        """Clear the conversation history"""
        self.conversation_history = []

    def get_welcome_message(self) -> str:
        """Generate a creative welcome message"""
        welcome_prompt = """Generate a warm, creative welcome message for DIA (Dementia Information Assistant). 
The message should:
- Be friendly and inviting (use 1-2 emojis thoughtfully)
- Mention that you're here to help with dementia-related questions
- Be creative but focused on dementia awareness
- Keep it to 3-4 sentences, warm and human-like
- At the end, include 2-3 relevant follow-up questions formatted like:

---
**You might also want to know:**
1. [Question about dementia]
2. [Question about dementia]
3. [Question about dementia]"""
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=[welcome_prompt],
                config=types.GenerateContentConfig(
                    temperature=0.7,
                    top_p=0.95,
                    max_output_tokens=200,
                    system_instruction=SYSTEM_PROMPT,
                )
            )
            
            welcome_text = response.text.strip()
            
            # Add to conversation history
            self.conversation_history.append(
                types.Content(
                    role="model",
                    parts=[types.Part(text=welcome_text)]
                )
            )
            
            return welcome_text
        
        except Exception:
            # Fallback welcome message
            return """Hello! I'm DIA, your Dementia Information Assistant. 💙 I'm here to help you learn about dementia awareness, caregiving, and support resources.

---
**You might also want to know:**
1. What is dementia and what are its early signs?
2. How can I support someone living with dementia?
3. What resources are available for caregivers in India?"""


def print_welcome():
    """Print welcome banner"""
    print("\n" + "="*60)
    print("  Welcome to DIA - Dementia Information Assistant")
    print("  (Optimized Version)")
    print("="*60)
    print("\nI'm here to help you learn about dementia in a friendly,")
    print("clear way. Ask me anything about dementia awareness,")
    print("symptoms, care, or support.")
    print("\nCommands:")
    print("  - Type your question to chat")
    print("  - Type 'clear' to start a new conversation")
    print("  - Type 'exit' or 'quit' to leave")
    print("\n" + "="*60 + "\n")


def main():
    """Main CLI loop for DIA"""
    
    try:
        # Initialize DIA agent
        print("Initializing DIA Agent...")
        agent = DIAAgent()
        print_welcome()
        
        # Generate and display welcome message
        print("\n🤖 DIA: ", end="", flush=True)
        welcome_msg = agent.get_welcome_message()
        print(welcome_msg)
        
        # Main conversation loop
        while True:
            try:
                # Get user input
                user_input = input("\n🧑 You: ").strip()
                
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.lower() in ['exit', 'quit', 'bye']:
                    print("\n👋 Thank you for using DIA. Take care!")
                    break
                
                if user_input.lower() == 'clear':
                    agent.clear_history()
                    print("\n✨ Conversation history cleared. Starting fresh!")
                    continue
                
                # Generate and display response
                print("\n🤖 DIA: ", end="", flush=True)
                agent.chat(user_input)
            
            except KeyboardInterrupt:
                print("\n\n👋 Thank you for using DIA. Take care!")
                break
            except Exception as e:
                print(f"\n❌ Error: {str(e)}")
                continue
    
    except ValueError as e:
        print(f"\n❌ Configuration Error: {str(e)}")
        print("\nPlease ensure you have:")
        print("1. Created a .env file with:")
        print("   - GOOGLE_CLOUD_PROJECT")
        print("   - GOOGLE_CLOUD_LOCATION")
        print("   - RAG_CORPUS")
        print("2. Set up Google Cloud authentication")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Fatal Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()