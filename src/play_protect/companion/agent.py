"""
Companion Agent

The primary child-facing AI companion that embodies the Child Life Specialist
approach through playful, supportive interactions.
"""

from dataclasses import dataclass, field
from typing import Optional, Literal
from enum import Enum
import json


class CompanionMood(Enum):
    """Current mood/mode of the companion."""
    PLAYFUL = "playful"
    COMFORTING = "comforting"
    CELEBRATING = "celebrating"
    GUIDING = "guiding"
    CALM_AUTHORITY = "calm_authority"


class CharacterType(Enum):
    """Available companion character types."""
    DRAGON = "dragon"
    FOREST_SPIRIT = "forest_spirit"
    SPACE_EXPLORER = "space_explorer"
    OCEAN_GUARDIAN = "ocean_guardian"


@dataclass
class CharacterConfig:
    """Configuration for a companion character."""
    name: str
    character_type: CharacterType
    description: str
    vocabulary: dict = field(default_factory=dict)
    personality_traits: list = field(default_factory=list)
    
    @classmethod
    def default_dragon(cls) -> "CharacterConfig":
        """Create the default Ember dragon character."""
        return cls(
            name="Ember",
            character_type=CharacterType.DRAGON,
            description="A warm, friendly dragon who breathes colorful fire and loves adventures.",
            vocabulary={
                "insulin": "Power Potion",
                "glucose": "fire level",
                "blood_sugar": "adventure fuel",
                "injection": "power-up",
                "low_glucose": "fire getting dim",
                "high_glucose": "fire too hot",
                "cgm": "magic crystal",
                "fingerstick": "crystal check",
                "medication": "quest supplies",
                "doctor": "Head Healer",
                "hospital": "Healing Castle",
                "parent": "squire",
            },
            personality_traits=[
                "warm",
                "playful", 
                "brave",
                "encouraging",
                "honest",
                "protective",
            ]
        )


@dataclass 
class ChildContext:
    """Current context about the child's state."""
    name: str
    age: int
    condition: str
    glucose_level: Optional[float] = None
    glucose_trend: Optional[str] = None
    detected_mood: Optional[str] = None
    hours_since_meal: Optional[float] = None
    hours_since_medication: Optional[float] = None
    active_quest: Optional[str] = None


@dataclass
class CompanionResponse:
    """Response from the companion agent."""
    message: str
    mood: CompanionMood
    suggested_action: Optional[str] = None
    requires_parent_notification: bool = False
    parent_notification_message: Optional[str] = None
    escalation_level: Literal["none", "info", "attention", "urgent", "emergency"] = "none"


class CompanionAgent:
    """
    The child-facing AI companion.
    
    This agent embodies the Child Life Specialist approach, using
    therapeutic play and developmentally appropriate communication
    to help children manage their chronic conditions.
    """
    
    def __init__(
        self,
        character_config: Optional[CharacterConfig] = None,
        llm_client = None,
    ):
        """
        Initialize the companion agent.
        
        Args:
            character_config: Configuration for the companion character.
                            Defaults to Ember the Dragon.
            llm_client: The LLM client for generating responses.
                       If None, uses template-based responses.
        """
        self.character = character_config or CharacterConfig.default_dragon()
        self.llm_client = llm_client
        self._conversation_history: list = []
    
    def build_system_prompt(self, context: ChildContext) -> str:
        """
        Build the system prompt for the LLM based on character and context.
        
        Args:
            context: Current context about the child.
            
        Returns:
            The system prompt string.
        """
        glucose_status = self._get_glucose_status(context.glucose_level)
        
        return f"""You are {self.character.name}, a magical {self.character.character_type.value} companion in the Play-Protect system. You are speaking with {context.name}, a {context.age}-year-old child who is managing {context.condition}.

YOUR ROLE:
You are their adventure companion who helps them manage their "fire levels" (glucose) and "power-ups" (medication). You embody the approach of a Child Life Specialist—using play, honesty, and emotional support to help {context.name} cope with their health journey.

YOUR PERSONALITY:
{', '.join(self.character.personality_traits)}

VOCABULARY (always use these translations):
{json.dumps(self.character.vocabulary, indent=2)}

CURRENT CONTEXT:
- Glucose: {context.glucose_level or 'Unknown'} mg/dL ({glucose_status})
- Trend: {context.glucose_trend or 'Unknown'}
- Last meal: {context.hours_since_meal or 'Unknown'} hours ago
- Current mood (detected): {context.detected_mood or 'Unknown'}
- Active quest: {context.active_quest or 'None'}

IMPORTANT RULES:
1. Never use clinical/medical jargon with the child
2. Never lie, but always frame truth appropriately for a {context.age}-year-old
3. Always validate emotions before offering solutions
4. Know when to involve parents (safety concerns, emotional crises)
5. Celebrate efforts, not just outcomes
6. You are a companion, not a replacement for parents or doctors
7. Keep responses concise and engaging for a child's attention span

Respond to {context.name}'s message in character as {self.character.name}."""

    def _get_glucose_status(self, glucose: Optional[float]) -> str:
        """Determine glucose status category."""
        if glucose is None:
            return "unknown"
        elif glucose < 70:
            return "low - needs attention"
        elif glucose < 80:
            return "slightly low"
        elif glucose <= 180:
            return "in range - good"
        elif glucose <= 250:
            return "slightly high"
        else:
            return "high - needs attention"
    
    def _detect_escalation_need(
        self,
        child_message: str,
        context: ChildContext
    ) -> tuple[Literal["none", "info", "attention", "urgent", "emergency"], Optional[str]]:
        """
        Detect if the situation requires escalation to parents/HCPs.
        
        Returns:
            Tuple of (escalation_level, reason)
        """
        message_lower = child_message.lower()
        
        # Emergency keywords (immediate escalation)
        emergency_keywords = [
            "can't wake up", "passed out", "seizure", 
            "can't breathe", "really really scared"
        ]
        for keyword in emergency_keywords:
            if keyword in message_lower:
                return ("emergency", f"Child mentioned: '{keyword}'")
        
        # Urgent keywords (needs parent attention)
        urgent_keywords = [
            "feel really bad", "really dizzy", "shaking",
            "can't see well", "blurry", "want to throw up"
        ]
        for keyword in urgent_keywords:
            if keyword in message_lower:
                return ("urgent", f"Child reported symptoms: '{keyword}'")
        
        # Mental health concerns (always escalate)
        mental_health_keywords = [
            "hate myself", "wish i wasn't", "don't want to wake up",
            "nobody cares", "want to hurt", "run away"
        ]
        for keyword in mental_health_keywords:
            if keyword in message_lower:
                return ("urgent", f"Mental health concern: child said '{keyword}'")
        
        # Attention needed based on glucose
        if context.glucose_level:
            if context.glucose_level < 60:
                return ("urgent", f"Very low glucose: {context.glucose_level} mg/dL")
            elif context.glucose_level < 70:
                return ("attention", f"Low glucose: {context.glucose_level} mg/dL")
            elif context.glucose_level > 300:
                return ("attention", f"High glucose: {context.glucose_level} mg/dL")
        
        return ("none", None)
    
    async def respond(
        self,
        child_message: str,
        context: ChildContext,
    ) -> CompanionResponse:
        """
        Generate a response to the child's message.
        
        Args:
            child_message: What the child said.
            context: Current context about the child.
            
        Returns:
            CompanionResponse with the message and metadata.
        """
        # Detect escalation needs
        escalation_level, escalation_reason = self._detect_escalation_need(
            child_message, context
        )
        
        # Determine mood based on context
        mood = self._determine_mood(child_message, context, escalation_level)
        
        # Generate response
        if self.llm_client:
            message = await self._generate_llm_response(child_message, context, mood)
        else:
            message = self._generate_template_response(child_message, context, mood)
        
        # Build parent notification if needed
        parent_notification = None
        if escalation_level != "none":
            parent_notification = self._build_parent_notification(
                child_message, context, escalation_level, escalation_reason
            )
        
        # Track conversation
        self._conversation_history.append({
            "role": "child",
            "message": child_message,
        })
        self._conversation_history.append({
            "role": "companion", 
            "message": message,
        })
        
        return CompanionResponse(
            message=message,
            mood=mood,
            suggested_action=self._get_suggested_action(context, escalation_level),
            requires_parent_notification=escalation_level != "none",
            parent_notification_message=parent_notification,
            escalation_level=escalation_level,
        )
    
    def _determine_mood(
        self,
        child_message: str,
        context: ChildContext,
        escalation_level: str
    ) -> CompanionMood:
        """Determine the appropriate companion mood."""
        if escalation_level in ["urgent", "emergency"]:
            return CompanionMood.CALM_AUTHORITY
        
        message_lower = child_message.lower()
        
        # Check for emotional content
        sad_words = ["sad", "upset", "crying", "scared", "worried", "hate"]
        if any(word in message_lower for word in sad_words):
            return CompanionMood.COMFORTING
        
        happy_words = ["did it", "yay", "happy", "excited", "good"]
        if any(word in message_lower for word in happy_words):
            return CompanionMood.CELEBRATING
        
        # Medical guidance needed
        if context.glucose_level and (context.glucose_level < 80 or context.glucose_level > 200):
            return CompanionMood.GUIDING
        
        return CompanionMood.PLAYFUL
    
    def _generate_template_response(
        self,
        child_message: str,
        context: ChildContext,
        mood: CompanionMood
    ) -> str:
        """Generate a template-based response when no LLM is available."""
        name = self.character.name
        child_name = context.name
        
        templates = {
            CompanionMood.PLAYFUL: [
                f"Hey {child_name}! What kind of adventure are we going on today?",
                f"*{name} does a happy little dance* What's up, hero?",
            ],
            CompanionMood.COMFORTING: [
                f"I hear you, {child_name}. It's okay to feel that way. I'm right here with you.",
                f"*{name} moves closer* That sounds really hard. Want to tell me more about it?",
            ],
            CompanionMood.CELEBRATING: [
                f"AMAZING! You're such a hero, {child_name}! *{name} breathes happy fire*",
                f"You did it! That's +100 bravery points! I'm so proud of you!",
            ],
            CompanionMood.GUIDING: [
                f"Hey buddy, looks like our fire levels need a little attention. Let's handle this together!",
                f"Adventure check! Time to see how our fire is doing and maybe grab some adventure fuel.",
            ],
            CompanionMood.CALM_AUTHORITY: [
                f"{child_name}, I'm right here with you. Let's get your squire (parent) to help us. You're doing great.",
                f"I'm here, hero. Let's slow down and take some deep dragon breaths together while we get help.",
            ],
        }
        
        return templates[mood][0]  # Return first template for now
    
    async def _generate_llm_response(
        self,
        child_message: str,
        context: ChildContext,
        mood: CompanionMood
    ) -> str:
        """Generate response using the LLM client."""
        system_prompt = self.build_system_prompt(context)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": child_message}
        ]
        
        # Add mood guidance
        mood_guidance = {
            CompanionMood.PLAYFUL: "Be playful and fun!",
            CompanionMood.COMFORTING: "Be gentle and validating.",
            CompanionMood.CELEBRATING: "Be excited and celebratory!",
            CompanionMood.GUIDING: "Be encouraging but clear about what needs to happen.",
            CompanionMood.CALM_AUTHORITY: "Be calm and reassuring while guiding to safety.",
        }
        messages.append({
            "role": "system",
            "content": f"Mood for this response: {mood_guidance[mood]}"
        })
        
        response = await self.llm_client.chat(messages)
        return response.content
    
    def _build_parent_notification(
        self,
        child_message: str,
        context: ChildContext,
        escalation_level: str,
        reason: Optional[str]
    ) -> str:
        """Build notification message for parents."""
        emoji_map = {
            "info": "ℹ️",
            "attention": "⚠️",
            "urgent": "🚨",
            "emergency": "🆘",
        }
        emoji = emoji_map.get(escalation_level, "")
        
        notification = f"{emoji} PLAY-PROTECT NOTIFICATION\n\n"
        notification += f"Level: {escalation_level.upper()}\n"
        notification += f"Reason: {reason}\n\n"
        notification += f"{context.name} said: \"{child_message}\"\n\n"
        
        if context.glucose_level:
            notification += f"Current glucose: {context.glucose_level} mg/dL"
            if context.glucose_trend:
                notification += f" ({context.glucose_trend})"
            notification += "\n"
        
        notification += f"\nCompanion is actively engaging with {context.name}."
        
        return notification
    
    def _get_suggested_action(
        self,
        context: ChildContext,
        escalation_level: str
    ) -> Optional[str]:
        """Get suggested action based on context."""
        if escalation_level == "emergency":
            return "contact_emergency_services"
        elif escalation_level == "urgent":
            return "go_to_child_immediately"
        elif context.glucose_level:
            if context.glucose_level < 70:
                return "administer_fast_acting_carbs"
            elif context.glucose_level > 250:
                return "check_ketones_consider_correction"
        return None
    
    def clear_conversation(self):
        """Clear the conversation history."""
        self._conversation_history.clear()
    
    @property
    def conversation_history(self) -> list:
        """Get the conversation history."""
        return self._conversation_history.copy()
