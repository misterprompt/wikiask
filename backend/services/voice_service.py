# -*- coding: utf-8 -*-
"""
🎤 VOICE SERVICE - Speech-to-Text & Text-to-Speech
===================================================
Service vocal pour WikiAsk utilisant:
- STT: Whisper API (OpenAI) ou Web Speech (frontend)
- TTS: Edge TTS (Microsoft, gratuit et haute qualité)
"""

import asyncio
import logging
import os
import tempfile
import base64
from typing import Optional, Dict, List
from pathlib import Path

import httpx

logger = logging.getLogger(__name__)

# ══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION VOIX PAR LANGUE
# ══════════════════════════════════════════════════════════════════════════════

# Voix Edge TTS de haute qualité par langue
VOICE_MAP = {
    # Français
    "fr": {
        "default": "fr-FR-DeniseNeural",
        "male": "fr-FR-HenriNeural",
        "female": "fr-FR-DeniseNeural",
        "alternatives": ["fr-FR-EloiseNeural", "fr-FR-YvesNeural"]
    },
    # Anglais
    "en": {
        "default": "en-US-AriaNeural",
        "male": "en-US-GuyNeural",
        "female": "en-US-AriaNeural",
        "alternatives": ["en-US-JennyNeural", "en-GB-SoniaNeural"]
    },
    # Espagnol
    "es": {
        "default": "es-ES-ElviraNeural",
        "male": "es-ES-AlvaroNeural",
        "female": "es-ES-ElviraNeural",
        "alternatives": ["es-MX-DaliaNeural"]
    },
    # Allemand
    "de": {
        "default": "de-DE-KatjaNeural",
        "male": "de-DE-ConradNeural",
        "female": "de-DE-KatjaNeural",
        "alternatives": ["de-AT-IngridNeural"]
    },
    # Italien
    "it": {
        "default": "it-IT-ElsaNeural",
        "male": "it-IT-DiegoNeural",
        "female": "it-IT-ElsaNeural",
        "alternatives": ["it-IT-IsabellaNeural"]
    },
    # Portugais
    "pt": {
        "default": "pt-BR-FranciscaNeural",
        "male": "pt-BR-AntonioNeural",
        "female": "pt-BR-FranciscaNeural",
        "alternatives": ["pt-PT-RaquelNeural"]
    },
    # Hébreu
    "he": {
        "default": "he-IL-HilaNeural",
        "male": "he-IL-AvriNeural",
        "female": "he-IL-HilaNeural",
        "alternatives": []
    },
    # Arabe
    "ar": {
        "default": "ar-SA-ZariyahNeural",
        "male": "ar-SA-HamedNeural",
        "female": "ar-SA-ZariyahNeural",
        "alternatives": ["ar-EG-SalmaNeural"]
    },
    # Chinois
    "zh": {
        "default": "zh-CN-XiaoxiaoNeural",
        "male": "zh-CN-YunxiNeural",
        "female": "zh-CN-XiaoxiaoNeural",
        "alternatives": ["zh-CN-XiaoyiNeural"]
    },
    # Japonais
    "ja": {
        "default": "ja-JP-NanamiNeural",
        "male": "ja-JP-KeitaNeural",
        "female": "ja-JP-NanamiNeural",
        "alternatives": ["ja-JP-AoiNeural"]
    },
    # Coréen
    "ko": {
        "default": "ko-KR-SunHiNeural",
        "male": "ko-KR-InJoonNeural",
        "female": "ko-KR-SunHiNeural",
        "alternatives": []
    },
    # Russe
    "ru": {
        "default": "ru-RU-SvetlanaNeural",
        "male": "ru-RU-DmitryNeural",
        "female": "ru-RU-SvetlanaNeural",
        "alternatives": ["ru-RU-DariyaNeural"]
    },
}


def get_voice_for_language(lang: str, gender: str = "default") -> str:
    """Retourne la voix appropriée pour une langue."""
    lang_code = lang.split("-")[0].lower()
    voice_config = VOICE_MAP.get(lang_code, VOICE_MAP["en"])
    return voice_config.get(gender, voice_config["default"])


# ══════════════════════════════════════════════════════════════════════════════
# TEXT-TO-SPEECH SERVICE (Edge TTS)
# ══════════════════════════════════════════════════════════════════════════════

class TextToSpeechService:
    """
    Service TTS utilisant Edge TTS (gratuit, haute qualité).
    """
    
    def __init__(self):
        self._edge_tts_available = None
    
    async def _check_edge_tts(self) -> bool:
        """Vérifie si edge-tts est installé."""
        if self._edge_tts_available is not None:
            return self._edge_tts_available
        
        try:
            import edge_tts
            self._edge_tts_available = True
        except ImportError:
            logger.warning("edge-tts not installed. Run: pip install edge-tts")
            self._edge_tts_available = False
        
        return self._edge_tts_available
    
    async def synthesize(
        self,
        text: str,
        lang: str = "fr",
        voice: Optional[str] = None,
        rate: str = "+0%",
        pitch: str = "+0Hz"
    ) -> Optional[bytes]:
        """
        Convertit du texte en audio MP3.
        
        Args:
            text: Texte à convertir
            lang: Code langue (fr, en, etc.)
            voice: Voix spécifique ou None pour auto
            rate: Vitesse (ex: "+10%", "-15%")
            pitch: Tonalité (ex: "+5Hz", "-10Hz")
            
        Returns:
            Bytes audio MP3 ou None si erreur
        """
        if not await self._check_edge_tts():
            return None
        
        if not text or len(text.strip()) < 1:
            return None
        
        import edge_tts
        
        # Sélectionner la voix
        if not voice:
            voice = get_voice_for_language(lang)
        
        try:
            # Limiter la longueur du texte
            text_to_speak = text[:5000]  # Max 5000 chars
            
            # Créer la communication
            communicate = edge_tts.Communicate(
                text=text_to_speak,
                voice=voice,
                rate=rate,
                pitch=pitch
            )
            
            # Collecter l'audio en mémoire
            audio_data = b""
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_data += chunk["data"]
            
            return audio_data
            
        except Exception as e:
            logger.error(f"TTS synthesis error: {e}")
            return None
    
    async def synthesize_to_base64(
        self,
        text: str,
        lang: str = "fr",
        voice: Optional[str] = None
    ) -> Optional[str]:
        """
        Convertit du texte en audio base64 (pour envoi HTTP).
        
        Returns:
            String base64 de l'audio MP3
        """
        audio_bytes = await self.synthesize(text, lang, voice)
        if audio_bytes:
            return base64.b64encode(audio_bytes).decode('utf-8')
        return None
    
    async def synthesize_to_file(
        self,
        text: str,
        output_path: str,
        lang: str = "fr",
        voice: Optional[str] = None
    ) -> bool:
        """
        Convertit du texte en fichier audio MP3.
        
        Returns:
            True si succès
        """
        audio_bytes = await self.synthesize(text, lang, voice)
        if audio_bytes:
            try:
                with open(output_path, 'wb') as f:
                    f.write(audio_bytes)
                return True
            except Exception as e:
                logger.error(f"Error writing audio file: {e}")
        return False
    
    def get_available_voices(self, lang: Optional[str] = None) -> List[Dict]:
        """Liste les voix disponibles."""
        voices = []
        
        target_langs = [lang] if lang else VOICE_MAP.keys()
        
        for lang_code in target_langs:
            if lang_code in VOICE_MAP:
                config = VOICE_MAP[lang_code]
                voices.append({
                    "language": lang_code,
                    "default": config["default"],
                    "male": config["male"],
                    "female": config["female"],
                    "alternatives": config["alternatives"]
                })
        
        return voices


# ══════════════════════════════════════════════════════════════════════════════
# SPEECH-TO-TEXT SERVICE (Whisper API)
# ══════════════════════════════════════════════════════════════════════════════

class SpeechToTextService:
    """
    Service STT utilisant OpenAI Whisper API.
    Fallback: Web Speech API côté frontend.
    """
    
    def __init__(self):
        self.openai_key = os.getenv("OPENAI_API_KEY", "")
        self.groq_key = os.getenv("GROQ_API_KEY", "")
    
    async def transcribe(
        self,
        audio_data: bytes,
        language: Optional[str] = None,
        prompt: Optional[str] = None
    ) -> Optional[str]:
        """
        Transcrit de l'audio en texte.
        
        Args:
            audio_data: Bytes audio (webm, mp3, wav, etc.)
            language: Code langue (fr, en, etc.) ou None pour auto
            prompt: Contexte optionnel pour améliorer la transcription
            
        Returns:
            Texte transcrit
        """
        # Essayer Groq Whisper (gratuit et rapide)
        if self.groq_key:
            result = await self._transcribe_groq(audio_data, language, prompt)
            if result:
                return result
        
        # Fallback OpenAI Whisper
        if self.openai_key:
            result = await self._transcribe_openai(audio_data, language, prompt)
            if result:
                return result
        
        logger.warning("No STT API key configured (GROQ_API_KEY or OPENAI_API_KEY)")
        return None
    
    async def _transcribe_groq(
        self,
        audio_data: bytes,
        language: Optional[str],
        prompt: Optional[str]
    ) -> Optional[str]:
        """Transcription via Groq Whisper API."""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Créer le fichier temporaire
                with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
                    f.write(audio_data)
                    temp_path = f.name
                
                try:
                    files = {
                        "file": ("audio.webm", open(temp_path, "rb"), "audio/webm"),
                        "model": (None, "whisper-large-v3"),
                    }
                    
                    if language:
                        files["language"] = (None, language)
                    if prompt:
                        files["prompt"] = (None, prompt)
                    
                    resp = await client.post(
                        "https://api.groq.com/openai/v1/audio/transcriptions",
                        headers={"Authorization": f"Bearer {self.groq_key}"},
                        files=files
                    )
                    
                    if resp.status_code == 200:
                        return resp.json().get("text", "")
                    else:
                        logger.warning(f"Groq STT error: {resp.status_code}")
                        
                finally:
                    os.unlink(temp_path)
                    
        except Exception as e:
            logger.error(f"Groq STT error: {e}")
        
        return None
    
    async def _transcribe_openai(
        self,
        audio_data: bytes,
        language: Optional[str],
        prompt: Optional[str]
    ) -> Optional[str]:
        """Transcription via OpenAI Whisper API."""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
                    f.write(audio_data)
                    temp_path = f.name
                
                try:
                    files = {
                        "file": ("audio.webm", open(temp_path, "rb"), "audio/webm"),
                        "model": (None, "whisper-1"),
                    }
                    
                    if language:
                        files["language"] = (None, language)
                    if prompt:
                        files["prompt"] = (None, prompt)
                    
                    resp = await client.post(
                        "https://api.openai.com/v1/audio/transcriptions",
                        headers={"Authorization": f"Bearer {self.openai_key}"},
                        files=files
                    )
                    
                    if resp.status_code == 200:
                        return resp.json().get("text", "")
                        
                finally:
                    os.unlink(temp_path)
                    
        except Exception as e:
            logger.error(f"OpenAI STT error: {e}")
        
        return None


# ══════════════════════════════════════════════════════════════════════════════
# INSTANCES GLOBALES
# ══════════════════════════════════════════════════════════════════════════════

tts_service = TextToSpeechService()
stt_service = SpeechToTextService()


# ══════════════════════════════════════════════════════════════════════════════
# EXPORTS
# ══════════════════════════════════════════════════════════════════════════════

async def text_to_speech(text: str, lang: str = "fr", voice: Optional[str] = None) -> Optional[bytes]:
    """Shortcut TTS."""
    return await tts_service.synthesize(text, lang, voice)

async def speech_to_text(audio: bytes, lang: Optional[str] = None) -> Optional[str]:
    """Shortcut STT."""
    return await stt_service.transcribe(audio, lang)

def get_voices(lang: Optional[str] = None) -> List[Dict]:
    """Liste les voix disponibles."""
    return tts_service.get_available_voices(lang)
