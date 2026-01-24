"""
Supervisor Agent

The central orchestrator that routes interactions to the appropriate
specialist agent based on context and risk assessment.
"""

from dataclasses import dataclass
from typing import Literal, Optional
from enum import Enum


class RouteDecision(Enum):
    """Possible routing decisions."""
    COMPANION = "companion"
    STORY = "story"
    MEDICAL_ALERTER = "medical_alerter"


@dataclass
class SupervisorContext:
    """Context used for routing decisions."""
    # Medical context
    risk_level: float
    glucose_level: Optional[float]
    glucose_trend: Optional[str]
    hours_since_medication: Optional[float]
    
    # Behavioral context
    detected_emotion: Optional[str]
    engagement_level: Optional[str]
    
    # Story context
    active_quest: Optional[str]
    quest_deadline_minutes: Optional[float]
    
    # Message context
    user_message: str
    message_intent: Optional[str]


class SupervisorAgent:
    """
    Routes interactions to the appropriate specialist agent.
    
    The supervisor monitors all incoming data and decides which agent
    should handle the current interaction based on:
    - Medical risk level
    - Child's emotional state
    - Active quests/story state
    - Time-sensitive events
    """
    
    # Risk thresholds for routing
    RISK_THRESHOLD_MEDICAL = 0.7
    RISK_THRESHOLD_GUIDED = 0.4
    
    def __init__(self):
        """Initialize the supervisor agent."""
        self._route_history: list = []
    
    def route(self, context: SupervisorContext) -> RouteDecision:
        """
        Determine which agent should handle the current interaction.
        
        Args:
            context: Current context for routing decision.
            
        Returns:
            RouteDecision indicating which agent to use.
        """
        decision = self._make_decision(context)
        self._route_history.append({
            "decision": decision,
            "risk_level": context.risk_level,
            "reason": self._get_decision_reason(context, decision),
        })
        return decision
    
    def _make_decision(self, context: SupervisorContext) -> RouteDecision:
        """Make the routing decision based on context."""
        # Priority 1: High medical risk always goes to medical alerter
        if context.risk_level >= self.RISK_THRESHOLD_MEDICAL:
            return RouteDecision.MEDICAL_ALERTER
        
        # Priority 2: Check for urgent message content
        if self._is_urgent_message(context.user_message):
            return RouteDecision.MEDICAL_ALERTER
        
        # Priority 3: Moderate risk with guided companion
        if context.risk_level >= self.RISK_THRESHOLD_GUIDED:
            # Still use companion but with medical awareness
            return RouteDecision.COMPANION
        
        # Priority 4: Active quest with deadline
        if context.active_quest and context.quest_deadline_minutes:
            if context.quest_deadline_minutes < 15:
                return RouteDecision.STORY
        
        # Priority 5: Story-related intent
        if context.message_intent in ["quest", "story", "progress", "reward"]:
            return RouteDecision.STORY
        
        # Default: Playful companion
        return RouteDecision.COMPANION
    
    def _is_urgent_message(self, message: str) -> bool:
        """Check if message content indicates urgency."""
        urgent_phrases = [
            "feel really bad",
            "can't see",
            "dizzy",
            "shaking",
            "help me",
            "scared",
            "something's wrong",
            "throw up",
            "passing out",
        ]
        message_lower = message.lower()
        return any(phrase in message_lower for phrase in urgent_phrases)
    
    def _get_decision_reason(
        self,
        context: SupervisorContext,
        decision: RouteDecision
    ) -> str:
        """Get human-readable reason for the routing decision."""
        if decision == RouteDecision.MEDICAL_ALERTER:
            if context.risk_level >= self.RISK_THRESHOLD_MEDICAL:
                return f"High risk level ({context.risk_level:.2f})"
            return "Urgent content detected in message"
        
        elif decision == RouteDecision.STORY:
            if context.active_quest:
                return f"Active quest: {context.active_quest}"
            return "Story-related intent detected"
        
        else:
            if context.risk_level >= self.RISK_THRESHOLD_GUIDED:
                return f"Moderate risk ({context.risk_level:.2f}) - guided companion mode"
            return "Normal interaction - playful mode"
    
    def calculate_risk_level(
        self,
        glucose: Optional[float],
        glucose_trend: Optional[str],
        detected_emotion: Optional[str],
        activity_level: Optional[str],
        hours_since_meal: Optional[float],
    ) -> float:
        """
        Calculate overall risk level from multiple signals.
        
        Args:
            glucose: Current glucose in mg/dL.
            glucose_trend: Trend direction.
            detected_emotion: Detected emotional state.
            activity_level: Current activity level.
            hours_since_meal: Hours since last meal.
            
        Returns:
            Risk level from 0.0 to 1.0.
        """
        risk_score = 0.0
        
        # Glucose-based risk (0-0.5)
        if glucose is not None:
            if glucose < 55:
                risk_score += 0.5
            elif glucose < 70:
                risk_score += 0.35
            elif glucose < 80:
                risk_score += 0.15
            elif glucose > 350:
                risk_score += 0.4
            elif glucose > 250:
                risk_score += 0.25
            elif glucose > 180:
                risk_score += 0.1
        
        # Trend-based risk (0-0.2)
        trend_risks = {
            "falling_fast": 0.2,
            "falling": 0.1,
            "stable": 0.0,
            "rising": 0.05,
            "rising_fast": 0.15,
        }
        risk_score += trend_risks.get(glucose_trend, 0.0)
        
        # Emotion-based risk (0-0.15)
        emotion_risks = {
            "distressed": 0.15,
            "anxious": 0.1,
            "tired": 0.1,  # Could indicate low glucose
            "sad": 0.05,
            "neutral": 0.0,
            "happy": 0.0,
        }
        risk_score += emotion_risks.get(detected_emotion, 0.0)
        
        # Activity context (0-0.1)
        if activity_level == "high" and glucose and glucose < 100:
            risk_score += 0.1  # High activity with lowish glucose
        
        # Time since meal (0-0.05)
        if hours_since_meal and hours_since_meal > 4:
            risk_score += 0.05
        
        return min(1.0, risk_score)
    
    def get_route_history(self) -> list:
        """Get history of routing decisions."""
        return self._route_history.copy()
    
    def clear_history(self):
        """Clear routing history."""
        self._route_history.clear()


def create_supervisor() -> SupervisorAgent:
    """Factory function to create a supervisor agent."""
    return SupervisorAgent()
