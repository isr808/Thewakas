"""
Vitals Processor

Integration with wearable devices for real-time health monitoring.
Handles CGM, heart rate, and activity data.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Callable
from datetime import datetime, timedelta
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class GlucoseTrend(Enum):
    """Glucose trend directions."""
    RISING_FAST = "rising_fast"  # > 3 mg/dL/min
    RISING = "rising"  # 1-3 mg/dL/min
    STABLE = "stable"  # -1 to 1 mg/dL/min
    FALLING = "falling"  # -3 to -1 mg/dL/min
    FALLING_FAST = "falling_fast"  # < -3 mg/dL/min


class GlucoseRange(Enum):
    """Glucose range categories."""
    VERY_LOW = "very_low"  # < 55
    LOW = "low"  # 55-70
    TARGET = "target"  # 70-180
    HIGH = "high"  # 180-250
    VERY_HIGH = "very_high"  # > 250


@dataclass
class GlucoseReading:
    """A single glucose reading from CGM."""
    value: float  # mg/dL
    timestamp: datetime
    trend: GlucoseTrend
    range_category: GlucoseRange
    sensor_quality: float  # 0.0 to 1.0
    is_calibrated: bool = True


@dataclass
class HeartRateReading:
    """Heart rate reading from wearable."""
    bpm: int
    timestamp: datetime
    activity_context: str  # "resting", "active", "sleeping"
    variability: Optional[float] = None  # HRV in ms


@dataclass
class ActivityReading:
    """Activity data from wearable."""
    level: str  # "sedentary", "light", "moderate", "vigorous"
    steps_last_hour: int
    active_minutes: int
    timestamp: datetime


@dataclass
class VitalsSnapshot:
    """Combined snapshot of all vitals."""
    glucose: Optional[GlucoseReading]
    heart_rate: Optional[HeartRateReading]
    activity: Optional[ActivityReading]
    timestamp: datetime
    
    # Computed fields
    is_urgent: bool = False
    urgency_reason: Optional[str] = None


class CGMDevice(Enum):
    """Supported CGM devices."""
    DEXCOM_G7 = "dexcom_g7"
    LIBRE_3 = "libre_3"
    MEDTRONIC_GUARDIAN = "medtronic_guardian"
    MOCK = "mock"


class VitalsProcessor:
    """
    Processes and integrates data from wearable health devices.
    
    Supports:
    - Continuous Glucose Monitors (CGM)
    - Heart rate monitors
    - Activity trackers
    
    Provides real-time analysis and trend detection.
    """
    
    # Glucose thresholds (mg/dL)
    GLUCOSE_VERY_LOW = 55
    GLUCOSE_LOW = 70
    GLUCOSE_TARGET_HIGH = 180
    GLUCOSE_HIGH = 250
    
    # Trend thresholds (mg/dL per minute)
    TREND_RISING_FAST = 3.0
    TREND_RISING = 1.0
    TREND_FALLING = -1.0
    TREND_FALLING_FAST = -3.0
    
    def __init__(
        self,
        cgm_device: CGMDevice = CGMDevice.MOCK,
        enable_heart_rate: bool = True,
        enable_activity: bool = True,
    ):
        """
        Initialize the vitals processor.
        
        Args:
            cgm_device: CGM device type for integration.
            enable_heart_rate: Enable heart rate monitoring.
            enable_activity: Enable activity tracking.
        """
        self.cgm_device = cgm_device
        self.enable_heart_rate = enable_heart_rate
        self.enable_activity = enable_activity
        
        self._glucose_history: List[GlucoseReading] = []
        self._heart_rate_history: List[HeartRateReading] = []
        self._activity_history: List[ActivityReading] = []
        
        self._alert_callbacks: List[Callable] = []
        
        logger.info(f"Vitals processor initialized (CGM: {cgm_device.value})")
    
    def process_glucose(
        self,
        value: float,
        timestamp: Optional[datetime] = None,
        sensor_quality: float = 1.0,
    ) -> GlucoseReading:
        """
        Process a glucose reading.
        
        Args:
            value: Glucose value in mg/dL.
            timestamp: Reading timestamp (defaults to now).
            sensor_quality: Sensor quality score (0-1).
            
        Returns:
            Processed GlucoseReading with trend and category.
        """
        timestamp = timestamp or datetime.now()
        
        # Calculate trend from history
        trend = self._calculate_glucose_trend(value, timestamp)
        
        # Determine range category
        range_cat = self._categorize_glucose(value)
        
        reading = GlucoseReading(
            value=value,
            timestamp=timestamp,
            trend=trend,
            range_category=range_cat,
            sensor_quality=sensor_quality,
        )
        
        # Store in history (keep last 24 hours)
        self._glucose_history.append(reading)
        self._cleanup_history()
        
        # Check for urgent conditions
        if self._is_urgent_glucose(reading):
            self._trigger_alert("glucose", reading)
        
        return reading
    
    def _calculate_glucose_trend(
        self,
        current_value: float,
        current_time: datetime
    ) -> GlucoseTrend:
        """Calculate glucose trend from recent readings."""
        if not self._glucose_history:
            return GlucoseTrend.STABLE
        
        # Get readings from last 15 minutes
        cutoff = current_time - timedelta(minutes=15)
        recent = [r for r in self._glucose_history if r.timestamp > cutoff]
        
        if not recent:
            return GlucoseTrend.STABLE
        
        # Calculate rate of change
        oldest = recent[0]
        time_diff = (current_time - oldest.timestamp).total_seconds() / 60
        
        if time_diff < 1:
            return GlucoseTrend.STABLE
        
        rate = (current_value - oldest.value) / time_diff
        
        if rate >= self.TREND_RISING_FAST:
            return GlucoseTrend.RISING_FAST
        elif rate >= self.TREND_RISING:
            return GlucoseTrend.RISING
        elif rate <= self.TREND_FALLING_FAST:
            return GlucoseTrend.FALLING_FAST
        elif rate <= self.TREND_FALLING:
            return GlucoseTrend.FALLING
        else:
            return GlucoseTrend.STABLE
    
    def _categorize_glucose(self, value: float) -> GlucoseRange:
        """Categorize glucose value into range."""
        if value < self.GLUCOSE_VERY_LOW:
            return GlucoseRange.VERY_LOW
        elif value < self.GLUCOSE_LOW:
            return GlucoseRange.LOW
        elif value <= self.GLUCOSE_TARGET_HIGH:
            return GlucoseRange.TARGET
        elif value <= self.GLUCOSE_HIGH:
            return GlucoseRange.HIGH
        else:
            return GlucoseRange.VERY_HIGH
    
    def _is_urgent_glucose(self, reading: GlucoseReading) -> bool:
        """Check if glucose reading requires urgent attention."""
        if reading.range_category in [GlucoseRange.VERY_LOW, GlucoseRange.VERY_HIGH]:
            return True
        
        if reading.range_category == GlucoseRange.LOW and \
           reading.trend in [GlucoseTrend.FALLING, GlucoseTrend.FALLING_FAST]:
            return True
        
        return False
    
    def process_heart_rate(
        self,
        bpm: int,
        timestamp: Optional[datetime] = None,
        activity_context: str = "unknown",
        variability: Optional[float] = None,
    ) -> HeartRateReading:
        """
        Process a heart rate reading.
        
        Args:
            bpm: Beats per minute.
            timestamp: Reading timestamp.
            activity_context: Current activity context.
            variability: Heart rate variability in ms.
            
        Returns:
            Processed HeartRateReading.
        """
        timestamp = timestamp or datetime.now()
        
        reading = HeartRateReading(
            bpm=bpm,
            timestamp=timestamp,
            activity_context=activity_context,
            variability=variability,
        )
        
        self._heart_rate_history.append(reading)
        self._cleanup_history()
        
        return reading
    
    def process_activity(
        self,
        level: str,
        steps_last_hour: int,
        active_minutes: int,
        timestamp: Optional[datetime] = None,
    ) -> ActivityReading:
        """
        Process an activity reading.
        
        Args:
            level: Activity level.
            steps_last_hour: Steps in the last hour.
            active_minutes: Active minutes.
            timestamp: Reading timestamp.
            
        Returns:
            Processed ActivityReading.
        """
        timestamp = timestamp or datetime.now()
        
        reading = ActivityReading(
            level=level,
            steps_last_hour=steps_last_hour,
            active_minutes=active_minutes,
            timestamp=timestamp,
        )
        
        self._activity_history.append(reading)
        self._cleanup_history()
        
        return reading
    
    def get_current_snapshot(self) -> VitalsSnapshot:
        """
        Get current snapshot of all vitals.
        
        Returns:
            VitalsSnapshot with latest readings from all sources.
        """
        glucose = self._glucose_history[-1] if self._glucose_history else None
        heart_rate = self._heart_rate_history[-1] if self._heart_rate_history else None
        activity = self._activity_history[-1] if self._activity_history else None
        
        is_urgent = False
        urgency_reason = None
        
        if glucose and self._is_urgent_glucose(glucose):
            is_urgent = True
            urgency_reason = f"Glucose {glucose.value} mg/dL ({glucose.range_category.value})"
        
        return VitalsSnapshot(
            glucose=glucose,
            heart_rate=heart_rate,
            activity=activity,
            timestamp=datetime.now(),
            is_urgent=is_urgent,
            urgency_reason=urgency_reason,
        )
    
    def get_time_in_range(self, hours: int = 24) -> dict:
        """
        Calculate time in range statistics.
        
        Args:
            hours: Number of hours to analyze.
            
        Returns:
            Dict with percentage time in each range.
        """
        cutoff = datetime.now() - timedelta(hours=hours)
        readings = [r for r in self._glucose_history if r.timestamp > cutoff]
        
        if not readings:
            return {"in_range": 0, "below": 0, "above": 0}
        
        in_range = sum(1 for r in readings if r.range_category == GlucoseRange.TARGET)
        below = sum(1 for r in readings if r.range_category in 
                   [GlucoseRange.LOW, GlucoseRange.VERY_LOW])
        above = sum(1 for r in readings if r.range_category in 
                   [GlucoseRange.HIGH, GlucoseRange.VERY_HIGH])
        
        total = len(readings)
        
        return {
            "in_range": round(in_range / total * 100, 1),
            "below": round(below / total * 100, 1),
            "above": round(above / total * 100, 1),
        }
    
    def predict_glucose(self, minutes_ahead: int = 30) -> Optional[float]:
        """
        Predict glucose value at future time.
        
        Args:
            minutes_ahead: Minutes to predict ahead.
            
        Returns:
            Predicted glucose value or None if insufficient data.
        """
        if len(self._glucose_history) < 3:
            return None
        
        # Simple linear extrapolation
        recent = self._glucose_history[-3:]
        
        # Calculate average rate of change
        total_change = recent[-1].value - recent[0].value
        time_span = (recent[-1].timestamp - recent[0].timestamp).total_seconds() / 60
        
        if time_span < 5:
            return None
        
        rate = total_change / time_span
        predicted = recent[-1].value + (rate * minutes_ahead)
        
        # Clamp to reasonable range
        return max(40, min(400, predicted))
    
    def register_alert_callback(self, callback: Callable):
        """
        Register callback for urgent alerts.
        
        Args:
            callback: Function to call with (alert_type, reading).
        """
        self._alert_callbacks.append(callback)
    
    def _trigger_alert(self, alert_type: str, reading):
        """Trigger registered alert callbacks."""
        for callback in self._alert_callbacks:
            try:
                callback(alert_type, reading)
            except Exception as e:
                logger.error(f"Alert callback error: {e}")
    
    def _cleanup_history(self):
        """Remove readings older than 24 hours."""
        cutoff = datetime.now() - timedelta(hours=24)
        
        self._glucose_history = [r for r in self._glucose_history 
                                 if r.timestamp > cutoff]
        self._heart_rate_history = [r for r in self._heart_rate_history 
                                    if r.timestamp > cutoff]
        self._activity_history = [r for r in self._activity_history 
                                  if r.timestamp > cutoff]


class MockCGMSimulator:
    """
    Simulator for testing CGM integration.
    
    Generates realistic glucose patterns for development and testing.
    """
    
    def __init__(self, base_glucose: float = 120.0):
        """
        Initialize the simulator.
        
        Args:
            base_glucose: Starting glucose value.
        """
        self.current_glucose = base_glucose
        self._trend_direction = 0
    
    def get_reading(self) -> tuple[float, GlucoseTrend]:
        """
        Get a simulated glucose reading.
        
        Returns:
            Tuple of (glucose_value, trend).
        """
        import random
        
        # Random walk with mean reversion
        change = random.gauss(0, 3)  # Normal distribution
        mean_reversion = (120 - self.current_glucose) * 0.1
        
        self.current_glucose += change + mean_reversion
        self.current_glucose = max(50, min(350, self.current_glucose))
        
        # Determine trend
        if change > 2:
            trend = GlucoseTrend.RISING
        elif change > 5:
            trend = GlucoseTrend.RISING_FAST
        elif change < -2:
            trend = GlucoseTrend.FALLING
        elif change < -5:
            trend = GlucoseTrend.FALLING_FAST
        else:
            trend = GlucoseTrend.STABLE
        
        return self.current_glucose, trend
    
    def simulate_low(self):
        """Simulate a hypoglycemic episode."""
        self.current_glucose = 65
    
    def simulate_high(self):
        """Simulate a hyperglycemic episode."""
        self.current_glucose = 280
