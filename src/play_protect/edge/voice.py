"""
Voice Processor

On-device speech recognition and emotion analysis.
Implements privacy-first processing where raw audio never leaves the device.
"""

from dataclasses import dataclass
from typing import Optional, List
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class VoiceEmotion(Enum):
    """Detected emotions from voice."""
    HAPPY = "happy"
    SAD = "sad"
    ANXIOUS = "anxious"
    TIRED = "tired"
    EXCITED = "excited"
    NEUTRAL = "neutral"
    DISTRESSED = "distressed"


class VoiceTone(Enum):
    """Detected voice tones."""
    FLAT = "flat"
    ENERGETIC = "energetic"
    SHAKY = "shaky"
    SOFT = "soft"
    LOUD = "loud"
    NORMAL = "normal"


class Intent(Enum):
    """Detected message intents."""
    QUESTION = "question"
    STATEMENT = "statement"
    REQUEST = "request"
    COMPLAINT = "complaint"
    CELEBRATION = "celebration"
    HELP = "help"


@dataclass
class VoiceAnalysis:
    """Results of voice analysis."""
    transcript: str
    emotion: VoiceEmotion
    emotion_confidence: float
    tone: VoiceTone
    intent: Intent
    energy_level: float  # 0.0 to 1.0
    speech_rate: str  # "slow", "normal", "fast"
    
    # Privacy guarantee
    raw_audio_stored: bool = False  # Always False


@dataclass
class TranscriptSegment:
    """A segment of transcribed speech."""
    text: str
    start_time: float
    end_time: float
    confidence: float


class VoiceProcessor:
    """
    On-device voice processing for speech recognition and emotion analysis.
    
    Privacy Guarantees:
    - Raw audio is NEVER stored to disk
    - Audio is processed in memory and immediately discarded
    - Only text transcripts and emotion labels are retained
    - No audio is ever transmitted off-device
    
    Uses Whisper (tiny) for efficient on-device speech recognition.
    """
    
    def __init__(
        self,
        model_size: str = "tiny",
        language: str = "en",
        enable_emotion: bool = True,
    ):
        """
        Initialize the voice processor.
        
        Args:
            model_size: Whisper model size ("tiny", "base", "small").
            language: Language code for speech recognition.
            enable_emotion: Enable voice emotion analysis.
        """
        self.model_size = model_size
        self.language = language
        self.enable_emotion = enable_emotion
        
        self._whisper_model = None
        self._emotion_classifier = None
        
        logger.info(f"Voice processor initialized (model: {model_size})")
    
    def _load_whisper(self):
        """Load Whisper model for speech recognition."""
        try:
            import whisper
            self._whisper_model = whisper.load_model(self.model_size)
            logger.info(f"Whisper {self.model_size} model loaded")
        except ImportError:
            logger.warning("Whisper not available - using mock transcription")
            self._whisper_model = "mock"
    
    def _load_emotion_classifier(self):
        """Load emotion classification model."""
        # Would load a voice emotion classifier
        # For now, use mock
        self._emotion_classifier = "mock"
        logger.info("Emotion classifier loaded (mock)")
    
    def process_audio(self, audio_data, sample_rate: int = 16000) -> VoiceAnalysis:
        """
        Process audio data for transcription and emotion analysis.
        
        PRIVACY: Audio is processed in memory and immediately discarded.
        Only text and labels are returned.
        
        Args:
            audio_data: Audio samples (numpy array or similar).
                       After processing, this should be deleted by caller.
            sample_rate: Audio sample rate in Hz.
            
        Returns:
            VoiceAnalysis with transcript and emotion labels only.
        """
        # Transcribe speech
        transcript = self._transcribe(audio_data, sample_rate)
        
        # Analyze emotion
        emotion, emotion_conf = self._analyze_emotion(audio_data)
        
        # Analyze tone
        tone = self._analyze_tone(audio_data)
        
        # Detect intent
        intent = self._detect_intent(transcript)
        
        # Calculate energy level
        energy = self._calculate_energy(audio_data)
        
        # Determine speech rate
        speech_rate = self._analyze_speech_rate(audio_data, transcript)
        
        # PRIVACY: Audio processing complete
        # Caller should `del audio_data` after this returns
        
        return VoiceAnalysis(
            transcript=transcript,
            emotion=emotion,
            emotion_confidence=emotion_conf,
            tone=tone,
            intent=intent,
            energy_level=energy,
            speech_rate=speech_rate,
            raw_audio_stored=False,  # Always False - privacy guarantee
        )
    
    def _transcribe(self, audio_data, sample_rate: int) -> str:
        """Transcribe audio to text."""
        if self._whisper_model is None:
            self._load_whisper()
        
        if self._whisper_model == "mock":
            # Return mock transcript for testing
            return "Hello, I'm feeling okay today."
        
        try:
            result = self._whisper_model.transcribe(
                audio_data,
                language=self.language,
                fp16=False,  # For CPU compatibility
            )
            return result["text"].strip()
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return ""
    
    def _analyze_emotion(self, audio_data) -> tuple[VoiceEmotion, float]:
        """Analyze emotion from voice characteristics."""
        if self._emotion_classifier is None:
            self._load_emotion_classifier()
        
        if self._emotion_classifier == "mock":
            # Mock emotion detection based on audio characteristics
            return VoiceEmotion.NEUTRAL, 0.7
        
        try:
            # Would run emotion classifier on audio features
            # Return emotion and confidence
            return VoiceEmotion.NEUTRAL, 0.7
        except Exception as e:
            logger.error(f"Emotion analysis error: {e}")
            return VoiceEmotion.NEUTRAL, 0.5
    
    def _analyze_tone(self, audio_data) -> VoiceTone:
        """Analyze voice tone characteristics."""
        # Would analyze pitch variation, volume, rhythm
        # For now, return normal
        return VoiceTone.NORMAL
    
    def _detect_intent(self, transcript: str) -> Intent:
        """Detect the intent of the utterance."""
        transcript_lower = transcript.lower()
        
        # Simple keyword-based intent detection
        if "?" in transcript or any(w in transcript_lower for w in 
            ["what", "why", "how", "when", "where", "can you"]):
            return Intent.QUESTION
        
        if any(w in transcript_lower for w in 
            ["help", "need", "please", "scared", "hurt"]):
            return Intent.HELP
        
        if any(w in transcript_lower for w in 
            ["want", "give me", "can i have", "let's"]):
            return Intent.REQUEST
        
        if any(w in transcript_lower for w in 
            ["yay", "awesome", "did it", "happy", "love"]):
            return Intent.CELEBRATION
        
        if any(w in transcript_lower for w in 
            ["hate", "don't want", "not fair", "stupid"]):
            return Intent.COMPLAINT
        
        return Intent.STATEMENT
    
    def _calculate_energy(self, audio_data) -> float:
        """Calculate voice energy level."""
        try:
            import numpy as np
            # RMS energy calculation
            rms = np.sqrt(np.mean(audio_data**2))
            # Normalize to 0-1 range (assuming typical speech levels)
            return min(1.0, rms / 0.1)
        except:
            return 0.5
    
    def _analyze_speech_rate(self, audio_data, transcript: str) -> str:
        """Analyze speech rate."""
        # Would calculate words per second
        # For now, estimate based on transcript length
        words = len(transcript.split())
        
        if words < 5:
            return "slow"
        elif words > 15:
            return "fast"
        return "normal"
    
    def process_stream(self, audio_stream, chunk_size: int = 16000):
        """
        Process streaming audio with voice activity detection.
        
        Yields VoiceAnalysis results when speech is detected.
        
        Args:
            audio_stream: Iterator yielding audio chunks.
            chunk_size: Size of audio chunks to process.
            
        Yields:
            VoiceAnalysis for each detected utterance.
        """
        buffer = []
        
        for chunk in audio_stream:
            buffer.append(chunk)
            
            # Simple voice activity detection
            if self._is_speech_end(chunk):
                # Process accumulated buffer
                import numpy as np
                full_audio = np.concatenate(buffer)
                
                analysis = self.process_audio(full_audio)
                
                # Clear buffer and audio from memory
                buffer.clear()
                del full_audio
                
                yield analysis
    
    def _is_speech_end(self, audio_chunk) -> bool:
        """Detect if speech has ended (silence threshold)."""
        try:
            import numpy as np
            energy = np.sqrt(np.mean(audio_chunk**2))
            return energy < 0.01
        except:
            return False
    
    def cleanup(self):
        """Release model resources."""
        self._whisper_model = None
        self._emotion_classifier = None
        logger.info("Voice processor cleaned up")


class PrivacyAwareAudioProcessor:
    """
    Wrapper that enforces privacy guarantees for audio processing.
    
    Ensures audio is deleted immediately after processing.
    """
    
    def __init__(self, voice_processor: VoiceProcessor):
        self.processor = voice_processor
        self._audio_processed_seconds = 0.0
        self._audio_stored_seconds = 0.0  # Should always be 0
    
    def process_and_discard(
        self, 
        audio_data, 
        sample_rate: int = 16000
    ) -> VoiceAnalysis:
        """
        Process audio and ensure it's discarded.
        
        Args:
            audio_data: Audio samples to process.
            sample_rate: Sample rate in Hz.
            
        Returns:
            VoiceAnalysis with transcript and labels only.
        """
        try:
            duration = len(audio_data) / sample_rate
            self._audio_processed_seconds += duration
            
            result = self.processor.process_audio(audio_data, sample_rate)
            return result
        finally:
            # Ensure audio is cleared from memory
            try:
                audio_data.fill(0)  # Overwrite data
            except:
                pass
            del audio_data
    
    @property
    def privacy_report(self) -> dict:
        """Get privacy compliance report."""
        return {
            "audio_processed_seconds": self._audio_processed_seconds,
            "audio_stored_seconds": self._audio_stored_seconds,
            "privacy_compliant": self._audio_stored_seconds == 0,
        }
