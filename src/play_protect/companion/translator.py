"""
Medical Translator

Translates medical concepts, alerts, and data into child-friendly
narrative language appropriate for the companion's character.
"""

from dataclasses import dataclass
from typing import Optional
from enum import Enum


class AlertType(Enum):
    """Types of medical alerts that need translation."""
    LOW_GLUCOSE = "low_glucose"
    HIGH_GLUCOSE = "high_glucose"
    MEDICATION_REMINDER = "medication_reminder"
    ACTIVITY_REMINDER = "activity_reminder"
    MEAL_REMINDER = "meal_reminder"
    DEVICE_ALERT = "device_alert"
    APPOINTMENT_REMINDER = "appointment_reminder"


class Urgency(Enum):
    """Urgency level of alerts."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class MedicalAlert:
    """A medical alert that needs translation."""
    alert_type: AlertType
    urgency: Urgency
    value: Optional[float] = None
    unit: Optional[str] = None
    clinical_message: str = ""
    action_required: str = ""


@dataclass
class TranslatedAlert:
    """A translated, child-friendly version of a medical alert."""
    narrative_message: str
    action_as_quest: str
    character_emotion: str
    suggested_game: Optional[str] = None


class MedicalTranslator:
    """
    Translates medical alerts and data into child-friendly narratives.
    
    This translator maintains consistent vocabulary and tone for the
    companion character while ensuring medical accuracy is preserved
    for parent/HCP communications.
    """
    
    def __init__(self, character_name: str = "Ember", theme: str = "dragon"):
        """
        Initialize the translator.
        
        Args:
            character_name: Name of the companion character.
            theme: Theme for vocabulary (dragon, forest, space, ocean).
        """
        self.character_name = character_name
        self.theme = theme
        self._vocabulary = self._get_theme_vocabulary(theme)
    
    def _get_theme_vocabulary(self, theme: str) -> dict:
        """Get vocabulary mappings for the given theme."""
        vocabularies = {
            "dragon": {
                "glucose": "fire level",
                "low_glucose": "fire getting dim",
                "high_glucose": "fire too hot",
                "insulin": "Power Potion",
                "medication": "quest supplies",
                "snack": "adventure fuel",
                "meal": "feast",
                "rest": "find a cozy cloud",
                "exercise": "flying practice",
                "check_device": "check our magic crystal",
                "doctor_visit": "visit the Head Healer",
                "feeling_good": "fire is perfect for flying",
                "take_action": "power up",
            },
            "forest": {
                "glucose": "forest magic",
                "low_glucose": "magic running low",
                "high_glucose": "too much sparkle",
                "insulin": "Forest Elixir",
                "medication": "healing herbs",
                "snack": "forest berries",
                "meal": "woodland feast",
                "rest": "rest in the grove",
                "exercise": "forest exploring",
                "check_device": "read the ancient rune",
                "doctor_visit": "visit the Wise Oak",
                "feeling_good": "forest magic is balanced",
                "take_action": "gather our strength",
            },
            "space": {
                "glucose": "fuel levels",
                "low_glucose": "running low on fuel",
                "high_glucose": "fuel overloading",
                "insulin": "Rocket Fuel Stabilizer",
                "medication": "mission supplies",
                "snack": "astronaut snack",
                "meal": "space station meal",
                "rest": "docking for rest",
                "exercise": "zero-G training",
                "check_device": "check mission control readings",
                "doctor_visit": "visit Space Command",
                "feeling_good": "all systems nominal",
                "take_action": "engage stabilizers",
            },
            "ocean": {
                "glucose": "tide levels",
                "low_glucose": "tide getting low",
                "high_glucose": "tide too high",
                "insulin": "Ocean Pearl",
                "medication": "treasure chest supplies",
                "snack": "sea treats",
                "meal": "underwater feast",
                "rest": "rest in the cove",
                "exercise": "swim training",
                "check_device": "check the compass",
                "doctor_visit": "visit the Wise Whale",
                "feeling_good": "tides are perfect",
                "take_action": "dive in",
            },
        }
        return vocabularies.get(theme, vocabularies["dragon"])
    
    def translate_alert(self, alert: MedicalAlert) -> TranslatedAlert:
        """
        Translate a medical alert into child-friendly narrative.
        
        Args:
            alert: The medical alert to translate.
            
        Returns:
            TranslatedAlert with narrative message and quest.
        """
        translator_map = {
            AlertType.LOW_GLUCOSE: self._translate_low_glucose,
            AlertType.HIGH_GLUCOSE: self._translate_high_glucose,
            AlertType.MEDICATION_REMINDER: self._translate_medication,
            AlertType.ACTIVITY_REMINDER: self._translate_activity,
            AlertType.MEAL_REMINDER: self._translate_meal,
            AlertType.DEVICE_ALERT: self._translate_device,
            AlertType.APPOINTMENT_REMINDER: self._translate_appointment,
        }
        
        translator = translator_map.get(alert.alert_type)
        if translator:
            return translator(alert)
        
        # Default translation
        return TranslatedAlert(
            narrative_message=f"Hey hero! {self.character_name} has a message for you!",
            action_as_quest="Time for a new adventure task!",
            character_emotion="curious",
        )
    
    def _translate_low_glucose(self, alert: MedicalAlert) -> TranslatedAlert:
        """Translate low glucose alert."""
        vocab = self._vocabulary
        value = alert.value or 0
        
        if alert.urgency == Urgency.CRITICAL:
            message = (
                f"Hey buddy, our {vocab['glucose']} is getting really {vocab['low_glucose']}! "
                f"We need some {vocab['snack']} right now to keep our adventure going!"
            )
            quest = f"URGENT QUEST: Find {vocab['snack']} immediately!"
            emotion = "concerned_but_calm"
            game = "breathing_exercise"
        elif alert.urgency == Urgency.HIGH:
            message = (
                f"Whoa! I'm noticing our {vocab['glucose']} is {vocab['low_glucose']}. "
                f"Time for some {vocab['snack']}! Let's {vocab['take_action']}!"
            )
            quest = f"Snack Quest: Grab some {vocab['snack']}!"
            emotion = "alert"
            game = "snack_hunt"
        else:
            message = (
                f"Hey hero! Our {vocab['glucose']} could use a little boost. "
                f"How about some {vocab['snack']}?"
            )
            quest = f"Optional Quest: {vocab['snack'].capitalize()} break!"
            emotion = "gentle_reminder"
            game = None
        
        return TranslatedAlert(
            narrative_message=message,
            action_as_quest=quest,
            character_emotion=emotion,
            suggested_game=game,
        )
    
    def _translate_high_glucose(self, alert: MedicalAlert) -> TranslatedAlert:
        """Translate high glucose alert."""
        vocab = self._vocabulary
        
        if alert.urgency == Urgency.CRITICAL:
            message = (
                f"Hey hero, our {vocab['glucose']} is {vocab['high_glucose']}! "
                f"Let's get your squire to help us with a {vocab['insulin']}."
            )
            quest = "Important Quest: Find your squire for a power-up!"
            emotion = "serious_but_supportive"
            game = "deep_breathing"
        elif alert.urgency == Urgency.HIGH:
            message = (
                f"Hmm, our {vocab['glucose']} is running a bit {vocab['high_glucose']}. "
                f"Maybe some {vocab['exercise']} would help, or we might need a {vocab['insulin']}!"
            )
            quest = f"Balance Quest: Time for some {vocab['exercise']}!"
            emotion = "encouraging"
            game = "movement_game"
        else:
            message = (
                f"Our {vocab['glucose']} is a tiny bit high. No worries! "
                f"Let's keep an eye on it together."
            )
            quest = "Watch Quest: Keep adventuring and we'll check again soon!"
            emotion = "calm"
            game = None
        
        return TranslatedAlert(
            narrative_message=message,
            action_as_quest=quest,
            character_emotion=emotion,
            suggested_game=game,
        )
    
    def _translate_medication(self, alert: MedicalAlert) -> TranslatedAlert:
        """Translate medication reminder."""
        vocab = self._vocabulary
        
        message = (
            f"Quest Alert! It's time for your {vocab['medication']}! "
            f"Ready to {vocab['take_action']}, hero?"
        )
        quest = f"Power-Up Quest: Take your {vocab['medication']}!"
        
        return TranslatedAlert(
            narrative_message=message,
            action_as_quest=quest,
            character_emotion="excited",
            suggested_game="reward_animation",
        )
    
    def _translate_activity(self, alert: MedicalAlert) -> TranslatedAlert:
        """Translate activity reminder."""
        vocab = self._vocabulary
        
        message = (
            f"Hey hero! It's been a while since we moved around. "
            f"How about some {vocab['exercise']}?"
        )
        quest = f"Movement Quest: Time for {vocab['exercise']}!"
        
        return TranslatedAlert(
            narrative_message=message,
            action_as_quest=quest,
            character_emotion="energetic",
            suggested_game="movement_challenge",
        )
    
    def _translate_meal(self, alert: MedicalAlert) -> TranslatedAlert:
        """Translate meal reminder."""
        vocab = self._vocabulary
        
        message = (
            f"I'm getting hungry, hero! Is it time for a {vocab['meal']}? "
            f"Adventures need fuel!"
        )
        quest = f"Feast Quest: Time for a {vocab['meal']}!"
        
        return TranslatedAlert(
            narrative_message=message,
            action_as_quest=quest,
            character_emotion="playful_hungry",
            suggested_game="meal_counting_game",
        )
    
    def _translate_device(self, alert: MedicalAlert) -> TranslatedAlert:
        """Translate device-related alert."""
        vocab = self._vocabulary
        
        message = (
            f"Hmm, let me {vocab['check_device']}... "
            f"Can you help me make sure it's working right?"
        )
        quest = f"Tech Quest: {vocab['check_device'].capitalize()}!"
        
        return TranslatedAlert(
            narrative_message=message,
            action_as_quest=quest,
            character_emotion="curious",
            suggested_game=None,
        )
    
    def _translate_appointment(self, alert: MedicalAlert) -> TranslatedAlert:
        """Translate appointment reminder."""
        vocab = self._vocabulary
        
        message = (
            f"Exciting news, hero! Tomorrow we get to {vocab['doctor_visit']}! "
            f"They're going to be so proud of your adventures!"
        )
        quest = f"Special Quest: {vocab['doctor_visit'].capitalize()}!"
        
        return TranslatedAlert(
            narrative_message=message,
            action_as_quest=quest,
            character_emotion="excited",
            suggested_game=None,
        )
    
    def translate_glucose_reading(
        self,
        value: float,
        trend: str,
        child_age: int
    ) -> str:
        """
        Translate a glucose reading into child-friendly text.
        
        Args:
            value: Glucose value in mg/dL.
            trend: Trend direction (rising, falling, stable).
            child_age: Age of child for age-appropriate language.
            
        Returns:
            Child-friendly description of the reading.
        """
        vocab = self._vocabulary
        
        # Determine status
        if value < 70:
            status = vocab["low_glucose"]
            emoji = "⬇️"
        elif value > 180:
            status = vocab["high_glucose"]
            emoji = "⬆️"
        else:
            status = vocab["feeling_good"]
            emoji = "✨"
        
        # Trend translation
        trend_map = {
            "rising_fast": "zooming up really fast",
            "rising": "climbing up",
            "stable": "nice and steady",
            "falling": "drifting down",
            "falling_fast": "dropping fast",
        }
        trend_text = trend_map.get(trend, "doing its thing")
        
        # Age-appropriate framing
        if child_age < 7:
            return f"Our {vocab['glucose']} is {status}! {emoji}"
        else:
            return f"Our {vocab['glucose']} is at {int(value)} and {trend_text}. That means: {status}! {emoji}"
    
    def get_vocabulary(self) -> dict:
        """Get the current vocabulary mapping."""
        return self._vocabulary.copy()
    
    def set_theme(self, theme: str):
        """
        Change the translation theme.
        
        Args:
            theme: New theme (dragon, forest, space, ocean).
        """
        self.theme = theme
        self._vocabulary = self._get_theme_vocabulary(theme)
