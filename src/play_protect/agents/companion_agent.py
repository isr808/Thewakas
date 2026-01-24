"""
Playful Companion Agent

The agent wrapper for the companion that integrates with the
multi-agent orchestration graph.
"""

from dataclasses import dataclass
from typing import Optional, Any
from play_protect.companion.agent import (
    CompanionAgent,
    ChildContext,
    CompanionResponse,
    CompanionMood,
    CharacterConfig,
)


@dataclass
class CompanionAgentInput:
    """Input state for the companion agent."""
    user_message: str
    child_name: str
    child_age: int
    condition: str
    glucose_level: Optional[float] = None
    glucose_trend: Optional[str] = None
    detected_mood: Optional[str] = None
    hours_since_meal: Optional[float] = None
    active_quest: Optional[str] = None
    risk_level: float = 0.0
    medical_guidance: Optional[str] = None  # From medical alerter


@dataclass
class CompanionAgentOutput:
    """Output from the companion agent."""
    response_text: str
    mood: str
    suggested_action: Optional[str]
    requires_escalation: bool
    escalation_level: str
    parent_notification: Optional[str]


class PlayfulCompanionAgent:
    """
    Agent wrapper for the companion in the multi-agent graph.
    
    This agent handles direct child interaction with a playful,
    supportive approach while being aware of medical context.
    """
    
    def __init__(
        self,
        character_config: Optional[CharacterConfig] = None,
        llm_client: Any = None,
    ):
        """
        Initialize the playful companion agent.
        
        Args:
            character_config: Character configuration.
            llm_client: LLM client for response generation.
        """
        self.companion = CompanionAgent(
            character_config=character_config,
            llm_client=llm_client,
        )
    
    async def process(self, input_state: CompanionAgentInput) -> CompanionAgentOutput:
        """
        Process an interaction through the companion agent.
        
        Args:
            input_state: The current state and child message.
            
        Returns:
            CompanionAgentOutput with response and metadata.
        """
        # Build child context
        context = ChildContext(
            name=input_state.child_name,
            age=input_state.child_age,
            condition=input_state.condition,
            glucose_level=input_state.glucose_level,
            glucose_trend=input_state.glucose_trend,
            detected_mood=input_state.detected_mood,
            hours_since_meal=input_state.hours_since_meal,
            active_quest=input_state.active_quest,
        )
        
        # Adjust behavior based on risk level
        adjusted_message = input_state.user_message
        if input_state.risk_level >= 0.4 and input_state.medical_guidance:
            # Add medical guidance context for the companion
            adjusted_message = f"{input_state.user_message} [GUIDANCE: {input_state.medical_guidance}]"
        
        # Get companion response
        response = await self.companion.respond(adjusted_message, context)
        
        return CompanionAgentOutput(
            response_text=response.message,
            mood=response.mood.value,
            suggested_action=response.suggested_action,
            requires_escalation=response.requires_parent_notification,
            escalation_level=response.escalation_level,
            parent_notification=response.parent_notification_message,
        )
    
    def process_sync(self, input_state: CompanionAgentInput) -> CompanionAgentOutput:
        """
        Synchronous version of process for non-async contexts.
        
        Args:
            input_state: The current state and child message.
            
        Returns:
            CompanionAgentOutput with response and metadata.
        """
        context = ChildContext(
            name=input_state.child_name,
            age=input_state.child_age,
            condition=input_state.condition,
            glucose_level=input_state.glucose_level,
            glucose_trend=input_state.glucose_trend,
            detected_mood=input_state.detected_mood,
            hours_since_meal=input_state.hours_since_meal,
            active_quest=input_state.active_quest,
        )
        
        # Use template response for sync
        from play_protect.companion.agent import CompanionMood
        mood = CompanionMood.PLAYFUL
        
        if input_state.risk_level >= 0.7:
            mood = CompanionMood.CALM_AUTHORITY
        elif input_state.risk_level >= 0.4:
            mood = CompanionMood.GUIDING
        elif input_state.detected_mood in ["sad", "anxious", "scared"]:
            mood = CompanionMood.COMFORTING
        
        message = self.companion._generate_template_response(
            input_state.user_message, context, mood
        )
        
        escalation_level, reason = self.companion._detect_escalation_need(
            input_state.user_message, context
        )
        
        parent_notification = None
        if escalation_level != "none":
            parent_notification = self.companion._build_parent_notification(
                input_state.user_message, context, escalation_level, reason
            )
        
        return CompanionAgentOutput(
            response_text=message,
            mood=mood.value,
            suggested_action=self.companion._get_suggested_action(context, escalation_level),
            requires_escalation=escalation_level != "none",
            escalation_level=escalation_level,
            parent_notification=parent_notification,
        )
    
    @property
    def character_name(self) -> str:
        """Get the companion character's name."""
        return self.companion.character.name
    
    @property
    def conversation_history(self) -> list:
        """Get conversation history."""
        return self.companion.conversation_history
    
    def clear_conversation(self):
        """Clear conversation history."""
        self.companion.clear_conversation()


def create_companion_agent(
    character_name: str = "Ember",
    llm_client: Any = None,
) -> PlayfulCompanionAgent:
    """
    Factory function to create a companion agent.
    
    Args:
        character_name: Name for the character (uses default dragon).
        llm_client: Optional LLM client.
        
    Returns:
        PlayfulCompanionAgent instance.
    """
    config = CharacterConfig.default_dragon()
    config.name = character_name
    return PlayfulCompanionAgent(character_config=config, llm_client=llm_client)
