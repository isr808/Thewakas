"""
SBAR Report Generator

Generates SBAR (Situation, Background, Assessment, Recommendation) reports
for healthcare provider communication.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class SBARReport:
    """
    SBAR (Situation, Background, Assessment, Recommendation) Report.
    
    Standard clinical communication format for handoffs and alerts.
    Used for healthcare provider notifications.
    """
    
    # Patient identification
    patient_name: str
    patient_id: Optional[str] = None
    
    # SBAR components
    situation: str = ""
    background: str = ""
    assessment: str = ""
    recommendation: str = ""
    
    # Metadata
    timestamp: datetime = field(default_factory=datetime.now)
    reporter: str = "Play-Protect System"
    urgency: str = "routine"  # routine, urgent, emergent
    
    def __str__(self) -> str:
        """Format report as readable string."""
        lines = [
            "=" * 60,
            "SBAR REPORT",
            "=" * 60,
            f"Patient: {self.patient_name}",
            f"Time: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"Urgency: {self.urgency.upper()}",
            "",
            "SITUATION:",
            f"  {self.situation}",
            "",
            "BACKGROUND:",
            f"  {self.background}",
            "",
            "ASSESSMENT:",
            f"  {self.assessment}",
            "",
            "RECOMMENDATION:",
            f"  {self.recommendation}",
            "",
            f"Reporter: {self.reporter}",
            "=" * 60,
        ]
        return "\n".join(lines)
    
    def to_dict(self) -> dict:
        """Convert to dictionary format."""
        return {
            "patient_name": self.patient_name,
            "patient_id": self.patient_id,
            "situation": self.situation,
            "background": self.background,
            "assessment": self.assessment,
            "recommendation": self.recommendation,
            "timestamp": self.timestamp.isoformat(),
            "reporter": self.reporter,
            "urgency": self.urgency,
        }
    
    def to_hl7_segment(self) -> str:
        """
        Format as HL7-compatible segment.
        
        For integration with legacy healthcare systems.
        """
        # Simplified HL7 OBX segment format
        segments = []
        
        # OBX segment for clinical notes
        note = f"S:{self.situation}|B:{self.background}|A:{self.assessment}|R:{self.recommendation}"
        segments.append(f"OBX|1|TX|SBAR^SBAR Report||{note}||||||F")
        
        return "\n".join(segments)
    
    def to_fhir_observation(self) -> dict:
        """
        Format as FHIR R4 Observation resource.
        
        For modern healthcare interoperability.
        """
        return {
            "resourceType": "Observation",
            "status": "final",
            "category": [{
                "coding": [{
                    "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                    "code": "clinical-note",
                    "display": "Clinical Note"
                }]
            }],
            "code": {
                "coding": [{
                    "system": "http://play-protect.health/fhir/observation-type",
                    "code": "sbar-report",
                    "display": "SBAR Report"
                }]
            },
            "subject": {
                "display": self.patient_name
            },
            "effectiveDateTime": self.timestamp.isoformat(),
            "component": [
                {
                    "code": {"text": "Situation"},
                    "valueString": self.situation
                },
                {
                    "code": {"text": "Background"},
                    "valueString": self.background
                },
                {
                    "code": {"text": "Assessment"},
                    "valueString": self.assessment
                },
                {
                    "code": {"text": "Recommendation"},
                    "valueString": self.recommendation
                }
            ]
        }


def create_sbar_report(
    patient_name: str,
    situation: str,
    background: str,
    assessment: str,
    recommendation: str,
    urgency: str = "routine",
    patient_id: Optional[str] = None,
) -> SBARReport:
    """
    Create an SBAR report.
    
    Args:
        patient_name: Name of the patient.
        situation: Current situation description.
        background: Relevant background information.
        assessment: Clinical assessment.
        recommendation: Recommended actions.
        urgency: Urgency level (routine, urgent, emergent).
        patient_id: Optional patient identifier.
        
    Returns:
        SBARReport instance.
    """
    return SBARReport(
        patient_name=patient_name,
        patient_id=patient_id,
        situation=situation,
        background=background,
        assessment=assessment,
        recommendation=recommendation,
        urgency=urgency,
    )


def create_glucose_sbar(
    patient_name: str,
    glucose: float,
    trend: str,
    child_statement: Optional[str] = None,
    hours_since_meal: Optional[float] = None,
    hours_since_insulin: Optional[float] = None,
) -> SBARReport:
    """
    Create SBAR report for glucose-related event.
    
    Args:
        patient_name: Name of the patient.
        glucose: Current glucose in mg/dL.
        trend: Glucose trend direction.
        child_statement: What the child reported.
        hours_since_meal: Hours since last meal.
        hours_since_insulin: Hours since last insulin.
        
    Returns:
        SBARReport for the glucose event.
    """
    # Determine urgency
    if glucose < 55 or glucose > 350:
        urgency = "emergent"
    elif glucose < 70 or glucose > 250:
        urgency = "urgent"
    else:
        urgency = "routine"
    
    # Build situation
    situation = f"Glucose: {glucose} mg/dL, trend: {trend}"
    if child_statement:
        situation += f". Child reported: '{child_statement}'"
    
    # Build background
    bg_parts = []
    if hours_since_meal is not None:
        bg_parts.append(f"Last meal {hours_since_meal:.1f} hours ago")
    if hours_since_insulin is not None:
        bg_parts.append(f"Last insulin {hours_since_insulin:.1f} hours ago")
    background = ". ".join(bg_parts) if bg_parts else "No additional background available."
    
    # Build assessment
    if glucose < 55:
        assessment = "Severe hypoglycemia. Immediate intervention required."
    elif glucose < 70:
        assessment = "Hypoglycemia. Fast-acting glucose recommended."
    elif glucose > 350:
        assessment = "Severe hyperglycemia. Check ketones. Consider correction."
    elif glucose > 250:
        assessment = "Hyperglycemia. Correction may be needed."
    else:
        assessment = "Glucose within acceptable range."
    
    # Build recommendation
    if glucose < 55:
        recommendation = "Administer 15-20g fast-acting glucose immediately. Consider glucagon if unresponsive. Recheck in 15 minutes."
    elif glucose < 70:
        recommendation = "Administer 15g fast-acting glucose. Recheck in 15 minutes. Follow up with protein/complex carb if needed."
    elif glucose > 350:
        recommendation = "Check urine/blood ketones. Administer correction per care plan. Contact healthcare provider if ketones present."
    elif glucose > 250:
        recommendation = "Consider correction dose per care plan. Ensure adequate hydration. Monitor trend."
    else:
        recommendation = "Continue routine monitoring."
    
    return SBARReport(
        patient_name=patient_name,
        situation=situation,
        background=background,
        assessment=assessment,
        recommendation=recommendation,
        urgency=urgency,
    )
