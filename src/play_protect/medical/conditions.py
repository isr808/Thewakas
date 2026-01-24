"""
Condition Configuration

Defines medical condition configurations including thresholds,
vocabularies, and care plan templates.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from pathlib import Path
import json


@dataclass
class MedicationConfig:
    """Configuration for a medication."""
    name: str
    friendly_name: str  # Child-friendly name
    typical_times: List[str]  # e.g., ["morning", "lunch", "dinner", "bedtime"]
    unit: str
    reminder_message: str


@dataclass
class ThresholdConfig:
    """Threshold configuration for a vital."""
    critical_low: Optional[float] = None
    low: Optional[float] = None
    target_low: Optional[float] = None
    target_high: Optional[float] = None
    high: Optional[float] = None
    critical_high: Optional[float] = None


@dataclass
class VocabularyConfig:
    """Vocabulary translations for a condition."""
    condition_name: str  # Child-friendly name for the condition
    monitoring: str  # What we call checking/monitoring
    treatment: str  # What we call treatment/medication
    feeling_good: str  # How we describe being in range
    feeling_low: str  # How we describe low readings
    feeling_high: str  # How we describe high readings
    custom_terms: Dict[str, str] = field(default_factory=dict)


@dataclass
class ConditionConfig:
    """Complete configuration for a medical condition."""
    condition_id: str
    display_name: str
    description: str
    
    # Monitoring configuration
    primary_vital: str  # e.g., "glucose", "peak_flow", "heart_rate"
    vital_unit: str
    thresholds: ThresholdConfig
    
    # Vocabulary for child communication
    vocabulary: VocabularyConfig
    
    # Medications
    medications: List[MedicationConfig] = field(default_factory=list)
    
    # Care plan elements
    care_plan_items: List[str] = field(default_factory=list)
    
    # Emergency information
    emergency_signs: List[str] = field(default_factory=list)
    emergency_actions: List[str] = field(default_factory=list)


def load_condition_config(condition_path: str) -> ConditionConfig:
    """
    Load condition configuration from file.
    
    Args:
        condition_path: Path to condition config file (YAML or JSON).
        
    Returns:
        ConditionConfig instance.
    """
    path = Path(condition_path)
    
    if path.suffix in ['.yaml', '.yml']:
        try:
            import yaml
            with open(path) as f:
                data = yaml.safe_load(f)
        except ImportError:
            raise ImportError("PyYAML required for YAML config files")
    else:
        with open(path) as f:
            data = json.load(f)
    
    return _parse_condition_config(data)


def _parse_condition_config(data: dict) -> ConditionConfig:
    """Parse condition config from dictionary."""
    # Parse thresholds
    thresholds_data = data.get("thresholds", {})
    thresholds = ThresholdConfig(
        critical_low=thresholds_data.get("critical_low"),
        low=thresholds_data.get("low"),
        target_low=thresholds_data.get("target_low"),
        target_high=thresholds_data.get("target_high"),
        high=thresholds_data.get("high"),
        critical_high=thresholds_data.get("critical_high"),
    )
    
    # Parse vocabulary
    vocab_data = data.get("vocabulary", {})
    vocabulary = VocabularyConfig(
        condition_name=vocab_data.get("condition_name", "health adventure"),
        monitoring=vocab_data.get("monitoring", "checking"),
        treatment=vocab_data.get("treatment", "medicine"),
        feeling_good=vocab_data.get("feeling_good", "doing great"),
        feeling_low=vocab_data.get("feeling_low", "needs attention"),
        feeling_high=vocab_data.get("feeling_high", "too high"),
        custom_terms=vocab_data.get("custom_terms", {}),
    )
    
    # Parse medications
    medications = []
    for med_data in data.get("medications", []):
        medications.append(MedicationConfig(
            name=med_data["name"],
            friendly_name=med_data.get("friendly_name", med_data["name"]),
            typical_times=med_data.get("typical_times", []),
            unit=med_data.get("unit", "dose"),
            reminder_message=med_data.get("reminder_message", "Time for your medicine!"),
        ))
    
    return ConditionConfig(
        condition_id=data["condition_id"],
        display_name=data["display_name"],
        description=data.get("description", ""),
        primary_vital=data["primary_vital"],
        vital_unit=data.get("vital_unit", ""),
        thresholds=thresholds,
        vocabulary=vocabulary,
        medications=medications,
        care_plan_items=data.get("care_plan_items", []),
        emergency_signs=data.get("emergency_signs", []),
        emergency_actions=data.get("emergency_actions", []),
    )


def get_default_t1d_config() -> ConditionConfig:
    """Get default Type 1 Diabetes configuration."""
    return ConditionConfig(
        condition_id="type1_diabetes",
        display_name="Type 1 Diabetes",
        description="Autoimmune condition affecting insulin production",
        primary_vital="glucose",
        vital_unit="mg/dL",
        thresholds=ThresholdConfig(
            critical_low=55,
            low=70,
            target_low=80,
            target_high=180,
            high=250,
            critical_high=350,
        ),
        vocabulary=VocabularyConfig(
            condition_name="fire-keeping adventure",
            monitoring="checking our fire levels",
            treatment="Power Potion",
            feeling_good="fire is perfect for flying",
            feeling_low="fire getting dim",
            feeling_high="fire too hot",
            custom_terms={
                "insulin": "Power Potion",
                "glucose": "fire level",
                "cgm": "magic crystal",
                "injection": "power-up",
                "carbs": "adventure fuel",
                "ketones": "smoke signals",
            }
        ),
        medications=[
            MedicationConfig(
                name="Rapid-acting insulin",
                friendly_name="Quick Power Potion",
                typical_times=["breakfast", "lunch", "dinner"],
                unit="units",
                reminder_message="Time for your Quick Power Potion to keep our fire just right!",
            ),
            MedicationConfig(
                name="Long-acting insulin",
                friendly_name="Slow Power Potion",
                typical_times=["bedtime"],
                unit="units",
                reminder_message="Time for your Slow Power Potion to protect you through the night!",
            ),
        ],
        care_plan_items=[
            "Check glucose before meals",
            "Count carbohydrates",
            "Administer meal-time insulin",
            "Check glucose at bedtime",
            "Administer long-acting insulin",
            "Treat lows promptly with fast-acting glucose",
            "Check ketones if glucose > 250",
        ],
        emergency_signs=[
            "Glucose below 55 mg/dL",
            "Unable to keep down food/drink",
            "Moderate or large ketones",
            "Confusion or loss of consciousness",
            "Severe nausea or vomiting",
        ],
        emergency_actions=[
            "Administer glucagon if unconscious",
            "Call 911 if unresponsive",
            "Give fast-acting glucose if conscious",
            "Contact healthcare provider for ketones",
            "Do not leave child alone",
        ],
    )


def get_default_asthma_config() -> ConditionConfig:
    """Get default Asthma configuration."""
    return ConditionConfig(
        condition_id="asthma",
        display_name="Asthma",
        description="Chronic respiratory condition",
        primary_vital="peak_flow",
        vital_unit="L/min",
        thresholds=ThresholdConfig(
            critical_low=50,  # % of personal best
            low=65,
            target_low=80,
            target_high=100,
            high=None,
            critical_high=None,
        ),
        vocabulary=VocabularyConfig(
            condition_name="wind-keeper adventure",
            monitoring="checking our wind power",
            treatment="Wind Boost",
            feeling_good="wind is flowing perfectly",
            feeling_low="wind needs a boost",
            feeling_high="wind is super strong",
            custom_terms={
                "inhaler": "Wind Boost",
                "peak_flow": "wind power meter",
                "nebulizer": "Cloud Machine",
                "wheeze": "squeaky breath",
                "trigger": "wind-stopper",
            }
        ),
        medications=[
            MedicationConfig(
                name="Rescue inhaler",
                friendly_name="Quick Wind Boost",
                typical_times=["as needed"],
                unit="puffs",
                reminder_message="Need a Quick Wind Boost? It'll help your breath flow better!",
            ),
            MedicationConfig(
                name="Controller inhaler",
                friendly_name="Daily Wind Shield",
                typical_times=["morning", "bedtime"],
                unit="puffs",
                reminder_message="Time for your Daily Wind Shield to keep your breath strong!",
            ),
        ],
        care_plan_items=[
            "Check peak flow daily",
            "Use controller inhaler as prescribed",
            "Avoid known triggers",
            "Keep rescue inhaler accessible",
            "Monitor for early warning signs",
        ],
        emergency_signs=[
            "Rescue inhaler not helping",
            "Difficulty speaking in sentences",
            "Blue lips or fingernails",
            "Severe chest tightness",
            "Peak flow below 50% personal best",
        ],
        emergency_actions=[
            "Use rescue inhaler (up to 4 puffs)",
            "Sit upright, stay calm",
            "Call 911 if no improvement",
            "Continue rescue inhaler every 20 min if needed",
        ],
    )
