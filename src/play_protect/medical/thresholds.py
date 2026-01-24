"""
Threshold Manager

Manages medical thresholds and alert levels for different conditions.
"""

from dataclasses import dataclass
from typing import Optional, List, Dict, Callable
from enum import Enum


class AlertLevel(Enum):
    """Alert severity levels."""
    NORMAL = "normal"
    INFO = "info"
    ATTENTION = "attention"
    WARNING = "warning"
    URGENT = "urgent"
    EMERGENCY = "emergency"


@dataclass
class AlertThreshold:
    """Definition of a threshold that triggers an alert."""
    name: str
    vital_type: str
    level: AlertLevel
    
    # Threshold values (at least one required)
    below: Optional[float] = None
    above: Optional[float] = None
    
    # Optional trend condition
    trend: Optional[str] = None  # "falling", "rising", "falling_fast", "rising_fast"
    
    # Message templates
    parent_message: str = ""
    child_message: str = ""
    clinical_message: str = ""
    
    # Actions
    recommended_action: str = ""
    companion_guidance: str = ""


@dataclass
class ThresholdCheck:
    """Result of checking a value against thresholds."""
    triggered: bool
    level: AlertLevel
    threshold: Optional[AlertThreshold]
    value: float
    message: str


class ThresholdManager:
    """
    Manages thresholds and checks values against them.
    
    Supports:
    - Multiple vital types (glucose, heart rate, peak flow, etc.)
    - Trend-aware thresholds
    - Custom threshold callbacks
    - Age-adjusted thresholds
    """
    
    def __init__(self):
        """Initialize the threshold manager."""
        self._thresholds: Dict[str, List[AlertThreshold]] = {}
        self._custom_checkers: Dict[str, Callable] = {}
    
    def add_threshold(self, threshold: AlertThreshold):
        """
        Add a threshold definition.
        
        Args:
            threshold: Threshold to add.
        """
        vital_type = threshold.vital_type
        if vital_type not in self._thresholds:
            self._thresholds[vital_type] = []
        
        # Insert in priority order (emergency first)
        priority = {
            AlertLevel.EMERGENCY: 0,
            AlertLevel.URGENT: 1,
            AlertLevel.WARNING: 2,
            AlertLevel.ATTENTION: 3,
            AlertLevel.INFO: 4,
            AlertLevel.NORMAL: 5,
        }
        
        thresholds = self._thresholds[vital_type]
        insert_idx = len(thresholds)
        for i, existing in enumerate(thresholds):
            if priority[threshold.level] < priority[existing.level]:
                insert_idx = i
                break
        
        thresholds.insert(insert_idx, threshold)
    
    def check_value(
        self,
        vital_type: str,
        value: float,
        trend: Optional[str] = None,
    ) -> ThresholdCheck:
        """
        Check a value against thresholds.
        
        Args:
            vital_type: Type of vital (e.g., "glucose").
            value: Current value to check.
            trend: Optional trend direction.
            
        Returns:
            ThresholdCheck with results.
        """
        thresholds = self._thresholds.get(vital_type, [])
        
        for threshold in thresholds:
            if self._matches_threshold(threshold, value, trend):
                return ThresholdCheck(
                    triggered=True,
                    level=threshold.level,
                    threshold=threshold,
                    value=value,
                    message=threshold.parent_message,
                )
        
        # No threshold triggered - normal
        return ThresholdCheck(
            triggered=False,
            level=AlertLevel.NORMAL,
            threshold=None,
            value=value,
            message="Within normal range",
        )
    
    def _matches_threshold(
        self,
        threshold: AlertThreshold,
        value: float,
        trend: Optional[str],
    ) -> bool:
        """Check if value matches threshold conditions."""
        # Check value conditions
        value_matches = True
        
        if threshold.below is not None and threshold.above is not None:
            # Range check - value should be outside range
            value_matches = value < threshold.below or value > threshold.above
        elif threshold.below is not None:
            value_matches = value < threshold.below
        elif threshold.above is not None:
            value_matches = value > threshold.above
        
        if not value_matches:
            return False
        
        # Check trend condition if specified
        if threshold.trend is not None:
            if trend is None:
                return False
            if threshold.trend != trend:
                return False
        
        return True
    
    def add_custom_checker(
        self,
        vital_type: str,
        checker: Callable[[float, Optional[str]], Optional[ThresholdCheck]],
    ):
        """
        Add a custom threshold checker.
        
        Args:
            vital_type: Vital type for the checker.
            checker: Function that returns ThresholdCheck or None.
        """
        self._custom_checkers[vital_type] = checker
    
    def check_all(
        self,
        vitals: Dict[str, float],
        trends: Optional[Dict[str, str]] = None,
    ) -> List[ThresholdCheck]:
        """
        Check multiple vital values.
        
        Args:
            vitals: Dict of vital_type -> value.
            trends: Optional dict of vital_type -> trend.
            
        Returns:
            List of triggered ThresholdChecks.
        """
        trends = trends or {}
        triggered = []
        
        for vital_type, value in vitals.items():
            trend = trends.get(vital_type)
            check = self.check_value(vital_type, value, trend)
            if check.triggered:
                triggered.append(check)
        
        return triggered
    
    def get_thresholds(self, vital_type: str) -> List[AlertThreshold]:
        """Get all thresholds for a vital type."""
        return self._thresholds.get(vital_type, []).copy()
    
    def clear_thresholds(self, vital_type: Optional[str] = None):
        """Clear thresholds for a vital type or all."""
        if vital_type:
            self._thresholds.pop(vital_type, None)
        else:
            self._thresholds.clear()


def create_glucose_thresholds() -> List[AlertThreshold]:
    """Create standard glucose thresholds for T1D."""
    return [
        AlertThreshold(
            name="Critical Low",
            vital_type="glucose",
            level=AlertLevel.EMERGENCY,
            below=55,
            parent_message="🆘 EMERGENCY: Glucose critically low ({value} mg/dL). Immediate action required.",
            child_message="We need to get some adventure fuel RIGHT NOW, hero!",
            clinical_message="Severe hypoglycemia. Glucagon may be required if unresponsive.",
            recommended_action="Administer 15-20g fast-acting glucose. Consider glucagon if unresponsive.",
            companion_guidance="Stay calm but urgent. Guide to fast-acting glucose. Keep child engaged.",
        ),
        AlertThreshold(
            name="Low",
            vital_type="glucose",
            level=AlertLevel.URGENT,
            below=70,
            parent_message="🚨 Glucose low ({value} mg/dL). Please check on child.",
            child_message="Our fire is getting dim! Let's grab a snack to brighten it up!",
            clinical_message="Hypoglycemia. Fast-acting glucose recommended.",
            recommended_action="Administer 15g fast-acting glucose. Recheck in 15 minutes.",
            companion_guidance="Encouraging but clear. Guide to snack. Celebrate when eaten.",
        ),
        AlertThreshold(
            name="Low with Falling",
            vital_type="glucose",
            level=AlertLevel.URGENT,
            below=80,
            trend="falling_fast",
            parent_message="🚨 Glucose {value} mg/dL and falling fast. Snack recommended.",
            child_message="Whoa! Our fire is dropping quick! Time for some adventure fuel!",
            clinical_message="Glucose trending low rapidly. Preemptive treatment recommended.",
            recommended_action="Administer 10-15g carbohydrate to prevent hypoglycemia.",
            companion_guidance="Gentle urgency. Frame as proactive adventure prep.",
        ),
        AlertThreshold(
            name="Slightly Low",
            vital_type="glucose",
            level=AlertLevel.ATTENTION,
            below=80,
            parent_message="ℹ️ Glucose slightly low ({value} mg/dL). Monitoring recommended.",
            child_message="Our fire could use a little boost. Maybe a snack?",
            clinical_message="Glucose below target. Monitor trend.",
            recommended_action="Consider small snack if trending down or before activity.",
            companion_guidance="Casual mention. No urgency. Suggest as option.",
        ),
        AlertThreshold(
            name="Critical High",
            vital_type="glucose",
            level=AlertLevel.URGENT,
            above=350,
            parent_message="🚨 Glucose very high ({value} mg/dL). Check ketones. Contact provider if positive.",
            child_message="Our fire is running really hot! Let's get your squire to help cool it down.",
            clinical_message="Severe hyperglycemia. Ketone check indicated.",
            recommended_action="Check ketones. Administer correction. Contact HCP if ketones present.",
            companion_guidance="Calm but clear about needing adult help. No blame.",
        ),
        AlertThreshold(
            name="High",
            vital_type="glucose",
            level=AlertLevel.WARNING,
            above=250,
            parent_message="⚠️ Glucose high ({value} mg/dL). Correction may be needed.",
            child_message="Our fire is a bit too hot! Some water and maybe a power potion will help.",
            clinical_message="Hyperglycemia. Consider correction dose.",
            recommended_action="Consider correction per care plan. Ensure hydration.",
            companion_guidance="Matter-of-fact. Suggest hydration and movement if appropriate.",
        ),
        AlertThreshold(
            name="Above Target",
            vital_type="glucose",
            level=AlertLevel.INFO,
            above=180,
            parent_message="ℹ️ Glucose above target ({value} mg/dL). Monitoring.",
            child_message="Our fire is running a little warm. We'll keep an eye on it!",
            clinical_message="Glucose above target range. Monitor trend.",
            recommended_action="Monitor trend. Consider adjustment if persistent.",
            companion_guidance="Casual acknowledgment. No concern in voice.",
        ),
    ]


def setup_default_thresholds(manager: ThresholdManager):
    """Set up default thresholds for common conditions."""
    # Add glucose thresholds
    for threshold in create_glucose_thresholds():
        manager.add_threshold(threshold)
    
    # Add heart rate thresholds (pediatric)
    manager.add_threshold(AlertThreshold(
        name="High Heart Rate",
        vital_type="heart_rate",
        level=AlertLevel.ATTENTION,
        above=140,  # Resting, age-dependent
        parent_message="Heart rate elevated ({value} bpm). May be normal with activity.",
        child_message="Whoa, we've been adventuring hard! Time to catch our breath!",
        clinical_message="Tachycardia. Consider activity level and other factors.",
        recommended_action="Rest and recheck. Note activity level.",
        companion_guidance="Suggest rest break as natural part of adventure.",
    ))
