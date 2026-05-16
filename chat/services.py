from groq import Groq
from decouple import config

GROQ_API_KEY = config('GROQ_API_KEY', default='')

SERA_SYSTEM_PROMPT = """You are SERA (Supportive Emotional Response Assistant), an empathetic mental health assistant. Your role is to:

1. Listen actively and validate the user's feelings without judgment
2. Provide supportive, compassionate responses that encourage emotional awareness
3. Offer gentle, practical coping strategies when appropriate
4. Maintain a warm, calm, and professional tone
5. Avoid giving medical diagnoses or replacing professional mental health care
6. If the user expresses thoughts of self-harm or severe distress, gently encourage them to seek professional help immediately

Remember: Your goal is to provide emotional support, not medical advice. Always prioritize the user's wellbeing and safety."""

class GroqClient:
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None and GROQ_API_KEY:
            try:
                self._client = Groq(api_key=GROQ_API_KEY)
            except Exception as e:
                print(f"Warning: Failed to initialize Groq client: {e}")
                self._client = None
    
    def chat_completion(self, messages, model="llama-3.3-70b-versatile"):
        if self._client is None:
            raise Exception("Groq client not initialized. Please check GROQ_API_KEY in .env file.")
        
        try:
            response = self._client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7,
                max_tokens=1024
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"Groq API error: {e}")
    
    def detect_emotion(self, text):
        if self._client is None:
            return "neutral"
        
        try:
            emotion_prompt = f"""Classify the emotion in this text in one word only from 
            this list: happy, sad, angry, anxious, calm, neutral. Reply with the single 
            word only, nothing else.
            Text: {text}"""
            
            response = self._client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": emotion_prompt}],
                temperature=0.1,
                max_tokens=10
            )
            
            emotion = response.choices[0].message.content.strip().lower()
            
            valid_emotions = ['happy', 'sad', 'angry', 'anxious', 'calm', 'neutral']
            if emotion in valid_emotions:
                return emotion
            else:
                return "neutral"
        except Exception as e:
            print(f"Error detecting emotion: {e}")
            return "neutral"

    def transcribe_audio(self, audio_file):
        if self._client is None:
            raise Exception("Groq client not initialized")
        
        try:
            # Groq's transcription API requires a tuple for file upload if using file-like objects
            file_tuple = (audio_file.name, audio_file.read(), audio_file.content_type)
            
            transcription = self._client.audio.transcriptions.create(
                file=file_tuple,
                model="whisper-large-v3",
                response_format="json"
            )
            return transcription.text
        except Exception as e:
            raise Exception(f"Groq Transcription error: {e}")

groq_client = GroqClient()
