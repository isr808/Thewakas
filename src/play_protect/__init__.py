"""
Play-Protect: Pediatric Chronic-Care Companion

A multi-agent agentic AI system that transforms pediatric chronic care
management into an engaging, child-friendly experience through digital
twin companions.

Core Modules:
- companion: Child-facing AI companion agents
- agents: Multi-agent orchestration layer
- edge: On-device privacy-first processing
- medical: Medical condition handling and SBAR reports
- stories: Narrative and quest management
"""

__version__ = "0.1.0"
__author__ = "Play-Protect Team"

from play_protect.companion.agent import CompanionAgent
from play_protect.agents.graph import create_play_protect_graph
from play_protect.medical.sbar import SBARReport

__all__ = [
    "CompanionAgent",
    "create_play_protect_graph", 
    "SBARReport",
]
