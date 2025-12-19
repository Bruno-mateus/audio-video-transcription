import os
from google import genai
from google.genai import types
from moviepy import VideoFileClip
import json
from dotenv import load_dotenv
from pydantic import BaseModel

# para ler as variaveis de ambiente
load_dotenv()


api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    pass
else:
    client = genai.Client(api_key=api_key)

class VideoAnalysis(BaseModel):
    title: str
    content: str
    topics: list[str]
    analysis: str

def extract_audio(video_path: str, audio_path: str):
    """
    Lib extrair audio do video
    """
    try:
        video = VideoFileClip(video_path)
        video.audio.write_audiofile(audio_path, logger=None)
        video.close()
    except Exception as e:
        raise RuntimeError(f"Error extracting audio: {e}")

def transcribe_with_gemini(audio_path: str) -> dict:
    try:
        print("Enviando audio para o Gemini...")
        myfile = client.files.upload(file=audio_path)
        model ="gemini-2.5-flash"
        
        prompt = """
        Analyze the provided audio and return ONLY a valid JSON object with the following structure:

{
  "title": "string",
  "content": "string",
  "topics": ["string"],
  "analysis": "string"
}

Instructions:
- Transcribe the audio fully in Brazilian Portuguese.
- The field "content" must contain the full transcription of the audio.
- The field "topics" must list the main topics discussed in the audio.
- The field "analysis" must be a detailed analytical report written as a high school professor, using clear didactic language, including:
  - Introduction
  - Development
  - Conclusion

Additional rules:
- Do not include any text outside the JSON object.
- Ensure the JSON is syntactically valid.
- Include tags like markdown to format the text.
        """
        
        print("Waiting for transcription...")
        response = client.models.generate_content(
            model=model,
            contents=[prompt, myfile],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=VideoAnalysis
            )
        )
        
  
        try:

             if response.parsed:
                 return response.parsed.model_dump()
             else:
                 return json.loads(response.text)
        except Exception:
            try:
                return json.loads(response.text)
            except:
                return {"title": "Error parsing JSON", "description": str(response.text)}
            
    except Exception as e:
         raise RuntimeError(f"Erro ao conectar ao Gemini: {e}")
