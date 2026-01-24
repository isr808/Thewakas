"""
Play-Protect Agent Graph

LangGraph-based multi-agent orchestration for the Play-Protect system.
This graph coordinates between companion, story, and medical alerter agents.
"""

from dataclasses import dataclass, field
from typing import Optional, Literal, Any, Dict
from enum import Enum


class AgentNode(Enum):
    """Available agent nodes in the graph."""
    PROCESS_INPUTS = "process_inputs"
    ASSESS_RISK = "assess_risk"
    SUPERVISOR = "supervisor"
    COMPANION = "companion"
    STORY = "story"
    MEDICAL_ALERTER = "medical_alerter"
    GENERATE_RESPONSE = "generate_response"


@dataclass
class PlayProtectState:
    """
    Central state object for the Play-Protect agent graph.
    
    This state is passed through all nodes and accumulates
    results from each processing step.
    """
    # Child identity
    child_name: str = ""
    child_age: int = 7
    condition: str = "Type 1 Diabetes"
    
    # Input signals
    user_message: str = ""
    voice_emotion: Optional[str] = None
    voice_tone: Optional[str] = None
    facial_expression: Optional[str] = None
    posture: Optional[str] = None
    
    # Vitals
    glucose_level: Optional[float] = None
    glucose_trend: Optional[str] = None
    heart_rate: Optional[int] = None
    activity_level: Optional[str] = None
    
    # Care plan context
    hours_since_meal: Optional[float] = None
    hours_since_medication: Optional[float] = None
    
    # Computed values
    risk_level: float = 0.0
    detected_emotion: Optional[str] = None  # Fused from voice + face
    route_decision: Optional[str] = None
    
    # Story state
    active_quest: Optional[str] = None
    quest_progress: float = 0.0
    story_chapter: int = 1
    
    # Output state
    companion_response: str = ""
    companion_mood: str = ""
    parent_alert: Optional[str] = None
    parent_alert_level: Optional[str] = None
    hcp_report: Optional[str] = None
    
    # Metadata
    current_node: str = ""
    processing_log: list = field(default_factory=list)


def process_inputs(state: PlayProtectState) -> PlayProtectState:
    """
    Process and fuse multimodal inputs.
    
    Combines voice emotion, facial expression, and other signals
    into a unified understanding of the child's state.
    """
    state.current_node = AgentNode.PROCESS_INPUTS.value
    
    # Fuse emotion signals
    if state.voice_emotion and state.facial_expression:
        # Simple fusion logic - could be ML-based in production
        emotion_priority = {
            "distressed": 5,
            "anxious": 4,
            "sad": 3,
            "tired": 3,
            "neutral": 1,
            "happy": 2,
            "excited": 2,
        }
        voice_priority = emotion_priority.get(state.voice_emotion, 1)
        face_priority = emotion_priority.get(state.facial_expression, 1)
        
        if voice_priority >= face_priority:
            state.detected_emotion = state.voice_emotion
        else:
            state.detected_emotion = state.facial_expression
    else:
        state.detected_emotion = state.voice_emotion or state.facial_expression
    
    state.processing_log.append({
        "node": "process_inputs",
        "detected_emotion": state.detected_emotion,
    })
    
    return state


def assess_risk(state: PlayProtectState) -> PlayProtectState:
    """
    Calculate overall risk level from all available signals.
    """
    state.current_node = AgentNode.ASSESS_RISK.value
    
    risk = 0.0
    
    # Glucose-based risk (0-0.5)
    if state.glucose_level is not None:
        if state.glucose_level < 55:
            risk += 0.5
        elif state.glucose_level < 70:
            risk += 0.35
        elif state.glucose_level < 80:
            risk += 0.15
        elif state.glucose_level > 350:
            risk += 0.4
        elif state.glucose_level > 250:
            risk += 0.25
        elif state.glucose_level > 180:
            risk += 0.1
    
    # Trend-based risk (0-0.2)
    trend_risks = {
        "falling_fast": 0.2,
        "falling": 0.1,
        "stable": 0.0,
        "rising": 0.05,
        "rising_fast": 0.15,
    }
    risk += trend_risks.get(state.glucose_trend or "", 0.0)
    
    # Emotion-based risk (0-0.15)
    emotion_risks = {
        "distressed": 0.15,
        "anxious": 0.1,
        "tired": 0.1,
        "sad": 0.05,
        "neutral": 0.0,
        "happy": 0.0,
    }
    risk += emotion_risks.get(state.detected_emotion or "", 0.0)
    
    # Message content risk
    urgent_phrases = [
        "feel really bad", "can't see", "dizzy", "shaking",
        "help me", "scared", "something's wrong",
    ]
    if any(phrase in state.user_message.lower() for phrase in urgent_phrases):
        risk += 0.2
    
    state.risk_level = min(1.0, risk)
    
    state.processing_log.append({
        "node": "assess_risk",
        "risk_level": state.risk_level,
    })
    
    return state


def supervisor_route(state: PlayProtectState) -> PlayProtectState:
    """
    Decide which agent should handle the current interaction.
    """
    state.current_node = AgentNode.SUPERVISOR.value
    
    # High risk -> Medical Alerter
    if state.risk_level >= 0.7:
        state.route_decision = "medical_alerter"
    # Moderate risk -> Companion with guidance
    elif state.risk_level >= 0.4:
        state.route_decision = "companion"
    # Active quest -> Story agent
    elif state.active_quest:
        story_intents = ["quest", "story", "what happens next", "reward"]
        if any(intent in state.user_message.lower() for intent in story_intents):
            state.route_decision = "story"
        else:
            state.route_decision = "companion"
    # Default -> Companion
    else:
        state.route_decision = "companion"
    
    state.processing_log.append({
        "node": "supervisor",
        "route_decision": state.route_decision,
        "risk_level": state.risk_level,
    })
    
    return state


def companion_node(state: PlayProtectState) -> PlayProtectState:
    """
    Process through the companion agent for child interaction.
    """
    state.current_node = AgentNode.COMPANION.value
    
    from play_protect.agents.companion_agent import (
        PlayfulCompanionAgent,
        CompanionAgentInput,
    )
    
    agent = PlayfulCompanionAgent()
    
    input_state = CompanionAgentInput(
        user_message=state.user_message,
        child_name=state.child_name,
        child_age=state.child_age,
        condition=state.condition,
        glucose_level=state.glucose_level,
        glucose_trend=state.glucose_trend,
        detected_mood=state.detected_emotion,
        hours_since_meal=state.hours_since_meal,
        active_quest=state.active_quest,
        risk_level=state.risk_level,
    )
    
    output = agent.process_sync(input_state)
    
    state.companion_response = output.response_text
    state.companion_mood = output.mood
    
    if output.requires_escalation:
        state.parent_alert = output.parent_notification
        state.parent_alert_level = output.escalation_level
    
    state.processing_log.append({
        "node": "companion",
        "mood": output.mood,
        "escalation": output.escalation_level,
    })
    
    return state


def story_node(state: PlayProtectState) -> PlayProtectState:
    """
    Process through the story agent for quest/narrative interactions.
    """
    state.current_node = AgentNode.STORY.value
    
    # Simple story response - would be more sophisticated in production
    if state.active_quest:
        state.companion_response = (
            f"Ah yes, hero! You're on the quest: {state.active_quest}! "
            f"You're {int(state.quest_progress * 100)}% of the way there. "
            "Keep going, you've got this!"
        )
    else:
        state.companion_response = (
            "Ready for a new adventure, hero? I've got an exciting quest "
            "waiting for you! Want to hear about it?"
        )
    
    state.companion_mood = "excited"
    
    state.processing_log.append({
        "node": "story",
        "active_quest": state.active_quest,
    })
    
    return state


def medical_alerter_node(state: PlayProtectState) -> PlayProtectState:
    """
    Process through the medical alerter for high-risk situations.
    """
    state.current_node = AgentNode.MEDICAL_ALERTER.value
    
    from play_protect.agents.medical_alerter import (
        MedicalAlerterAgent,
        MedicalContext,
    )
    
    agent = MedicalAlerterAgent()
    
    context = MedicalContext(
        child_name=state.child_name,
        child_age=state.child_age,
        condition=state.condition,
        glucose_level=state.glucose_level,
        glucose_trend=state.glucose_trend,
        heart_rate=state.heart_rate,
        detected_emotion=state.detected_emotion,
        detected_posture=state.posture,
        activity_level=state.activity_level,
        hours_since_meal=state.hours_since_meal,
        hours_since_medication=state.hours_since_medication,
        child_statement=state.user_message,
    )
    
    output = agent.process(context, state.risk_level)
    
    # Get companion guidance from medical alerter
    guidance = output.companion_instructions
    
    # Generate companion response with medical awareness
    from play_protect.agents.companion_agent import (
        PlayfulCompanionAgent,
        CompanionAgentInput,
    )
    
    companion = PlayfulCompanionAgent()
    companion_input = CompanionAgentInput(
        user_message=state.user_message,
        child_name=state.child_name,
        child_age=state.child_age,
        condition=state.condition,
        glucose_level=state.glucose_level,
        glucose_trend=state.glucose_trend,
        detected_mood=state.detected_emotion,
        hours_since_meal=state.hours_since_meal,
        risk_level=state.risk_level,
        medical_guidance=guidance,
    )
    
    companion_output = companion.process_sync(companion_input)
    
    state.companion_response = companion_output.response_text
    state.companion_mood = "calm_authority"
    
    if output.should_notify_parent:
        state.parent_alert = output.alert.parent_message
        state.parent_alert_level = output.alert.level.value
    
    if output.should_notify_hcp and output.alert.sbar_report:
        state.hcp_report = str(output.alert.sbar_report)
    
    state.processing_log.append({
        "node": "medical_alerter",
        "alert_level": output.alert.level.value,
        "notify_parent": output.should_notify_parent,
        "notify_hcp": output.should_notify_hcp,
    })
    
    return state


def generate_response(state: PlayProtectState) -> PlayProtectState:
    """
    Finalize the response for output.
    """
    state.current_node = AgentNode.GENERATE_RESPONSE.value
    
    state.processing_log.append({
        "node": "generate_response",
        "response_length": len(state.companion_response),
        "has_parent_alert": state.parent_alert is not None,
        "has_hcp_report": state.hcp_report is not None,
    })
    
    return state


def create_play_protect_graph():
    """
    Create the Play-Protect agent graph.
    
    Returns a callable that processes PlayProtectState through the graph.
    
    Note: This is a simplified implementation that doesn't require LangGraph.
    For production, you would use the actual LangGraph library.
    """
    
    def run_graph(initial_state: PlayProtectState) -> PlayProtectState:
        """Run the agent graph on the initial state."""
        state = initial_state
        
        # Step 1: Process inputs
        state = process_inputs(state)
        
        # Step 2: Assess risk
        state = assess_risk(state)
        
        # Step 3: Supervisor routing
        state = supervisor_route(state)
        
        # Step 4: Route to appropriate agent
        if state.route_decision == "medical_alerter":
            state = medical_alerter_node(state)
        elif state.route_decision == "story":
            state = story_node(state)
        else:
            state = companion_node(state)
        
        # Step 5: Generate final response
        state = generate_response(state)
        
        return state
    
    return run_graph


# Convenience function for quick testing
def process_interaction(
    message: str,
    child_name: str = "Emma",
    child_age: int = 7,
    glucose: Optional[float] = None,
    glucose_trend: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Process a single interaction through the graph.
    
    Args:
        message: What the child said.
        child_name: Child's name.
        child_age: Child's age.
        glucose: Current glucose level.
        glucose_trend: Glucose trend direction.
        
    Returns:
        Dict with response and metadata.
    """
    graph = create_play_protect_graph()
    
    state = PlayProtectState(
        user_message=message,
        child_name=child_name,
        child_age=child_age,
        glucose_level=glucose,
        glucose_trend=glucose_trend,
    )
    
    result = graph(state)
    
    return {
        "response": result.companion_response,
        "mood": result.companion_mood,
        "risk_level": result.risk_level,
        "route": result.route_decision,
        "parent_alert": result.parent_alert,
        "hcp_report": result.hcp_report,
        "processing_log": result.processing_log,
    }
