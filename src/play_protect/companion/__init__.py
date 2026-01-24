"""
Companion Module

Contains the child-facing AI companion agents that provide the
playful, supportive interface for children managing chronic conditions.
"""

from play_protect.companion.agent import CompanionAgent
from play_protect.companion.translator import MedicalTranslator

__all__ = ["CompanionAgent", "MedicalTranslator"]
