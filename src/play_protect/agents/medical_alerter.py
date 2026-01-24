"""
Medical Alerter Agent

Handles situations where medical intervention may be needed.
Generates SBAR reports and coordinates with parent/HCP notifications.
"""

from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime
from enum import Enum

from play_protect.medical.sbar import SBARReport, create_sbar_report


class AlertLevel(Enum):
    """Alert urgency levels."""
    INFO = "info"
    ATTENTION = "attention"
    WARNING = "warning"
    URGENT = "urgent"
    EMERGENCY = "emergency"


@dataclass
class MedicalContext:
    """Medical context for alert generation."""
    child_name: str
    child_age: int
    condition: str
    
    # Vitals
    glucose_level: Optional[float] = None
    glucose_trend: Optional[str] = None
    heart_rate: Optional[int] = None
    
    # Behavioral signals
    detected_emotion: Optional[str] = None
    detected_posture: Optional[str] = None
    activity_level: Optional[str] = None
    
    # Care plan context
    hours_since_meal: Optional[float] = None
    hours_since_medication: Optional[float] = None
    last_medication_dose: Optional[float] = None
    
    # Child input
    child_statement: Optional[str] = None


@dataclass
class MedicalAlert:
    """A medical alert with all relevant information."""
    level: AlertLevel
    title: str
    summary: str
    
    # For parent notification
    parent_message: str
    recommended_action: str
    
    # For healthcare provider
    sbar_report: Optional[SBARReport] = None
    
    # For companion integration
    companion_guidance: str = ""  # Instructions for companion agent
    calm_down_activity: Optional[str] = None
    
    # Metadata
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class AlerterOutput:
    """Output from the medical alerter agent."""
    alert: MedicalAlert
    should_notify_parent: bool
    should_notify_hcp: bool
    companion_should_engage: bool
    companion_instructions: str


class MedicalAlerterAgent:
    """
    Agent that handles medical alerting and escalation.
    
    This agent:
    1. Never speaks directly to the child in clinical terms
    2. Generates structured alerts for parents and HCPs
    3. Provides guidance to the companion agent for child interaction
    4. Initiates calm-down activities when appropriate
    """
    
    # Thresholds for glucose alerts
    GLUCOSE_CRITICAL_LOW = 55
    GLUCOSE_LOW = 70
    GLUCOSE_TARGET_LOW = 80
    GLUCOSE_TARGET_HIGH = 180
    GLUCOSE_HIGH = 250
    GLUCOSE_CRITICAL_HIGH = 350
    
    def __init__(self):
        """Initialize the medical alerter agent."""
        self._alert_history: List[MedicalAlert] = []
    
    def process(self, context: MedicalContext, risk_level: float) -> AlerterOutput:
        """
        Process medical context and generate appropriate alerts.
        
        Args:
            context: Current medical context.
            risk_level: Calculated risk level (0.0-1.0).
            
        Returns:
            AlerterOutput with alert and notification decisions.
        """
        # Determine alert level
        alert_level = self._determine_alert_level(context, risk_level)
        
        # Generate the alert
        alert = self._generate_alert(context, alert_level, risk_level)
        
        # Track alert
        self._alert_history.append(alert)
        
        # Determine notification targets
        should_notify_parent = alert_level in [
            AlertLevel.ATTENTION,
            AlertLevel.WARNING, 
            AlertLevel.URGENT,
            AlertLevel.EMERGENCY,
        ]
        
        should_notify_hcp = alert_level in [
            AlertLevel.URGENT,
            AlertLevel.EMERGENCY,
        ]
        
        # Companion should engage for all but INFO level
        companion_should_engage = alert_level != AlertLevel.INFO
        
        return AlerterOutput(
            alert=alert,
            should_notify_parent=should_notify_parent,
            should_notify_hcp=should_notify_hcp,
            companion_should_engage=companion_should_engage,
            companion_instructions=alert.companion_guidance,
        )
    
    def _determine_alert_level(
        self,
        context: MedicalContext,
        risk_level: float
    ) -> AlertLevel:
        """Determine the appropriate alert level."""
        # Risk-based escalation
        if risk_level >= 0.9:
            return AlertLevel.EMERGENCY
        elif risk_level >= 0.7:
            return AlertLevel.URGENT
        elif risk_level >= 0.5:
            return AlertLevel.WARNING
        elif risk_level >= 0.3:
            return AlertLevel.ATTENTION
        
        # Glucose-based escalation
        if context.glucose_level:
            if context.glucose_level < self.GLUCOSE_CRITICAL_LOW:
                return AlertLevel.EMERGENCY
            elif context.glucose_level < self.GLUCOSE_LOW:
                return AlertLevel.URGENT
            elif context.glucose_level > self.GLUCOSE_CRITICAL_HIGH:
                return AlertLevel.URGENT
            elif context.glucose_level > self.GLUCOSE_HIGH:
                return AlertLevel.WARNING
        
        return AlertLevel.INFO
    
    def _generate_alert(
        self,
        context: MedicalContext,
        level: AlertLevel,
        risk_level: float
    ) -> MedicalAlert:
        """Generate a complete medical alert."""
        # Generate SBAR for clinical documentation
        sbar = None
        if level in [AlertLevel.WARNING, AlertLevel.URGENT, AlertLevel.EMERGENCY]:
            sbar = self._generate_sbar(context, level, risk_level)
        
        # Generate alert content based on level
        if level == AlertLevel.EMERGENCY:
            return self._generate_emergency_alert(context, sbar)
        elif level == AlertLevel.URGENT:
            return self._generate_urgent_alert(context, sbar)
        elif level == AlertLevel.WARNING:
            return self._generate_warning_alert(context, sbar)
        elif level == AlertLevel.ATTENTION:
            return self._generate_attention_alert(context)
        else:
            return self._generate_info_alert(context)
    
    def _generate_sbar(
        self,
        context: MedicalContext,
        level: AlertLevel,
        risk_level: float
    ) -> SBARReport:
        """Generate SBAR clinical report."""
        # Build situation
        situation_parts = []
        if context.glucose_level:
            trend_text = f", {context.glucose_trend}" if context.glucose_trend else ""
            situation_parts.append(f"Glucose: {context.glucose_level} mg/dL{trend_text}")
        if context.child_statement:
            situation_parts.append(f'Child reported: "{context.child_statement}"')
        situation = ". ".join(situation_parts)
        
        # Build background
        background_parts = []
        if context.hours_since_meal:
            background_parts.append(f"Last meal: {context.hours_since_meal:.1f}h ago")
        if context.hours_since_medication:
            background_parts.append(f"Last medication: {context.hours_since_medication:.1f}h ago")
        if context.activity_level:
            background_parts.append(f"Activity level: {context.activity_level}")
        background = ". ".join(background_parts) or "No additional background."
        
        # Build assessment
        assessment_parts = [f"Risk level: {risk_level:.2f} ({level.value})"]
        if context.detected_emotion:
            assessment_parts.append(f"Detected emotion: {context.detected_emotion}")
        if context.detected_posture:
            assessment_parts.append(f"Posture: {context.detected_posture}")
        assessment = ". ".join(assessment_parts)
        
        # Build recommendation
        recommendation = self._get_recommendation(context, level)
        
        return create_sbar_report(
            patient_name=context.child_name,
            situation=situation,
            background=background,
            assessment=assessment,
            recommendation=recommendation,
        )
    
    def _get_recommendation(self, context: MedicalContext, level: AlertLevel) -> str:
        """Get clinical recommendation based on context."""
        if context.glucose_level:
            if context.glucose_level < self.GLUCOSE_CRITICAL_LOW:
                return "Immediate fast-acting glucose required. Consider glucagon if unresponsive. Emergency services may be needed."
            elif context.glucose_level < self.GLUCOSE_LOW:
                return "Administer 15g fast-acting carbohydrates. Recheck in 15 minutes. Monitor for symptom resolution."
            elif context.glucose_level > self.GLUCOSE_CRITICAL_HIGH:
                return "Check ketones. Correction dose per care plan. Contact healthcare provider if ketones present."
            elif context.glucose_level > self.GLUCOSE_HIGH:
                return "Consider correction dose per care plan. Ensure adequate hydration. Monitor trend."
        
        if level == AlertLevel.EMERGENCY:
            return "Immediate parent/caregiver attention required. Assess responsiveness. Call emergency services if needed."
        elif level == AlertLevel.URGENT:
            return "Parent should assess child immediately. Follow care plan for current symptoms."
        
        return "Continue monitoring. Follow standard care plan."
    
    def _generate_emergency_alert(
        self,
        context: MedicalContext,
        sbar: Optional[SBARReport]
    ) -> MedicalAlert:
        """Generate emergency level alert."""
        return MedicalAlert(
            level=AlertLevel.EMERGENCY,
            title="EMERGENCY - Immediate Attention Required",
            summary=f"{context.child_name} needs immediate help",
            parent_message=(
                f"🆘 EMERGENCY: {context.child_name} needs you NOW.\n\n"
                f"Glucose: {context.glucose_level or 'Unknown'} mg/dL\n"
                f"Child said: \"{context.child_statement or 'Not specified'}\"\n\n"
                f"Go to your child immediately. Call 911 if unresponsive."
            ),
            recommended_action="Go to child immediately. Assess responsiveness.",
            sbar_report=sbar,
            companion_guidance=(
                "Stay very calm. Keep child talking. Guide through deep breaths. "
                "Tell them help is on the way. Do NOT discuss medical details."
            ),
            calm_down_activity="guided_breathing",
        )
    
    def _generate_urgent_alert(
        self,
        context: MedicalContext,
        sbar: Optional[SBARReport]
    ) -> MedicalAlert:
        """Generate urgent level alert."""
        action = "fast-acting carbs" if context.glucose_level and context.glucose_level < 80 else "check on your child"
        
        return MedicalAlert(
            level=AlertLevel.URGENT,
            title="Urgent - Check on Child",
            summary=f"{context.child_name} needs attention soon",
            parent_message=(
                f"🚨 URGENT: Please check on {context.child_name}.\n\n"
                f"Glucose: {context.glucose_level or 'Unknown'} mg/dL ({context.glucose_trend or 'unknown trend'})\n"
                f"Child said: \"{context.child_statement or 'Not specified'}\"\n\n"
                f"Recommended: {action}\n\n"
                f"Companion is engaging {context.child_name} with calming activities."
            ),
            recommended_action=action,
            sbar_report=sbar,
            companion_guidance=(
                "Use encouraging, calm tone. Guide child to appropriate action (snack/rest). "
                "Keep them engaged with a story while waiting for parent."
            ),
            calm_down_activity="calm_story",
        )
    
    def _generate_warning_alert(
        self,
        context: MedicalContext,
        sbar: Optional[SBARReport]
    ) -> MedicalAlert:
        """Generate warning level alert."""
        return MedicalAlert(
            level=AlertLevel.WARNING,
            title="Warning - Attention Recommended",
            summary=f"{context.child_name}'s levels need attention",
            parent_message=(
                f"⚠️ Warning: {context.child_name}'s glucose needs attention.\n\n"
                f"Current: {context.glucose_level or 'Unknown'} mg/dL ({context.glucose_trend or 'unknown'})\n\n"
                f"Companion is guiding them. You may want to check in soon."
            ),
            recommended_action="Monitor and be ready to assist",
            sbar_report=sbar,
            companion_guidance=(
                "Guide child toward appropriate action in playful way. "
                "Frame as adventure quest. Celebrate when they take action."
            ),
            calm_down_activity=None,
        )
    
    def _generate_attention_alert(self, context: MedicalContext) -> MedicalAlert:
        """Generate attention level alert."""
        return MedicalAlert(
            level=AlertLevel.ATTENTION,
            title="Info - Minor Attention",
            summary=f"FYI about {context.child_name}",
            parent_message=(
                f"ℹ️ FYI: {context.child_name}'s glucose is slightly out of range.\n\n"
                f"Current: {context.glucose_level or 'Unknown'} mg/dL\n\n"
                f"Companion is providing gentle guidance. No immediate action needed."
            ),
            recommended_action="No immediate action needed",
            companion_guidance=(
                "Gentle reminder in playful terms. No urgency. "
                "Continue normal interaction with awareness."
            ),
            calm_down_activity=None,
        )
    
    def _generate_info_alert(self, context: MedicalContext) -> MedicalAlert:
        """Generate info level alert (logged but not notified)."""
        return MedicalAlert(
            level=AlertLevel.INFO,
            title="Info - Logged Event",
            summary="Routine check logged",
            parent_message="",  # Not sent
            recommended_action="None",
            companion_guidance="Continue normal playful interaction.",
            calm_down_activity=None,
        )
    
    def get_alert_history(self) -> List[MedicalAlert]:
        """Get history of generated alerts."""
        return self._alert_history.copy()
    
    def clear_history(self):
        """Clear alert history."""
        self._alert_history.clear()


def create_medical_alerter() -> MedicalAlerterAgent:
    """Factory function to create medical alerter agent."""
    return MedicalAlerterAgent()
