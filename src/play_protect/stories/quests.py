"""
Quest Management

Creates and manages quests that gamify health management tasks.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Callable
from datetime import datetime, timedelta
from enum import Enum


class QuestType(Enum):
    """Types of quests."""
    MEDICATION = "medication"
    MONITORING = "monitoring"
    MEAL = "meal"
    ACTIVITY = "activity"
    REST = "rest"
    ACHIEVEMENT = "achievement"
    STORY = "story"


class QuestStatus(Enum):
    """Quest completion status."""
    AVAILABLE = "available"
    ACTIVE = "active"
    COMPLETED = "completed"
    EXPIRED = "expired"
    SKIPPED = "skipped"


class QuestDifficulty(Enum):
    """Quest difficulty levels."""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    EPIC = "epic"


@dataclass
class QuestReward:
    """Rewards for completing a quest."""
    points: int = 10
    badge: Optional[str] = None
    story_unlock: Optional[str] = None
    special_animation: Optional[str] = None
    celebration_message: str = "Great job, hero!"


@dataclass
class Quest:
    """A quest for the child to complete."""
    quest_id: str
    quest_type: QuestType
    title: str
    description: str
    
    # Timing
    created_at: datetime = field(default_factory=datetime.now)
    deadline: Optional[datetime] = None
    reminder_before_minutes: int = 15
    
    # Status
    status: QuestStatus = QuestStatus.AVAILABLE
    completed_at: Optional[datetime] = None
    
    # Requirements
    difficulty: QuestDifficulty = QuestDifficulty.EASY
    requires_verification: bool = False
    
    # Rewards
    reward: QuestReward = field(default_factory=QuestReward)
    
    # Narrative
    narrative_intro: str = ""
    narrative_completion: str = ""
    companion_encouragement: str = ""
    
    def is_expired(self) -> bool:
        """Check if quest has expired."""
        if self.deadline and datetime.now() > self.deadline:
            return True
        return False
    
    def time_remaining(self) -> Optional[timedelta]:
        """Get time remaining until deadline."""
        if self.deadline:
            remaining = self.deadline - datetime.now()
            return remaining if remaining.total_seconds() > 0 else timedelta(0)
        return None


class QuestManager:
    """
    Manages quests for a child.
    
    Creates quests from care plan items, tracks completion,
    and manages the reward system.
    """
    
    def __init__(self, character_name: str = "Ember"):
        """
        Initialize the quest manager.
        
        Args:
            character_name: Companion character name for messages.
        """
        self.character_name = character_name
        self._active_quests: Dict[str, Quest] = {}
        self._completed_quests: List[Quest] = []
        self._quest_generators: Dict[QuestType, Callable] = {}
        
        # Set up default quest generators
        self._setup_default_generators()
    
    def _setup_default_generators(self):
        """Set up default quest generators for each type."""
        self._quest_generators = {
            QuestType.MEDICATION: self._generate_medication_quest,
            QuestType.MONITORING: self._generate_monitoring_quest,
            QuestType.MEAL: self._generate_meal_quest,
            QuestType.ACTIVITY: self._generate_activity_quest,
            QuestType.REST: self._generate_rest_quest,
        }
    
    def create_quest(
        self,
        quest_type: QuestType,
        **kwargs
    ) -> Quest:
        """
        Create a new quest.
        
        Args:
            quest_type: Type of quest to create.
            **kwargs: Additional parameters for the quest.
            
        Returns:
            Created Quest.
        """
        generator = self._quest_generators.get(quest_type)
        if generator:
            quest = generator(**kwargs)
        else:
            quest = self._generate_generic_quest(quest_type, **kwargs)
        
        self._active_quests[quest.quest_id] = quest
        return quest
    
    def _generate_medication_quest(
        self,
        medication_name: str = "Power Potion",
        deadline_minutes: int = 30,
        **kwargs
    ) -> Quest:
        """Generate a medication-related quest."""
        deadline = datetime.now() + timedelta(minutes=deadline_minutes)
        quest_id = f"med_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return Quest(
            quest_id=quest_id,
            quest_type=QuestType.MEDICATION,
            title=f"{medication_name} Power-Up!",
            description=f"Time to take your {medication_name} and charge up your shields!",
            deadline=deadline,
            requires_verification=True,
            reward=QuestReward(
                points=50,
                celebration_message=f"Amazing! Your shields are fully powered! {self.character_name} is so proud!",
                special_animation="shield_glow",
            ),
            narrative_intro=(
                f"Hero! Your magical shields need recharging. "
                f"The {medication_name} will make them glow bright!"
            ),
            narrative_completion=(
                "The shields shimmer with new energy! "
                "You're protected and ready for more adventures!"
            ),
            companion_encouragement=(
                f"You've got this, hero! {self.character_name} believes in you!"
            ),
        )
    
    def _generate_monitoring_quest(
        self,
        vital_type: str = "fire level",
        **kwargs
    ) -> Quest:
        """Generate a monitoring quest."""
        quest_id = f"check_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return Quest(
            quest_id=quest_id,
            quest_type=QuestType.MONITORING,
            title="Scout Mission!",
            description=f"Check your {vital_type} to see how the adventure is going!",
            difficulty=QuestDifficulty.EASY,
            reward=QuestReward(
                points=20,
                celebration_message="Great scouting, hero! Now we know how our fire is doing!",
            ),
            narrative_intro=(
                f"Time for a scout mission! Let's check your {vital_type} "
                "to make sure everything is perfect for adventuring!"
            ),
            narrative_completion=(
                "Mission complete! You're an excellent scout!"
            ),
            companion_encouragement=(
                f"{self.character_name} says: A good hero always checks the path ahead!"
            ),
        )
    
    def _generate_meal_quest(
        self,
        meal_type: str = "meal",
        **kwargs
    ) -> Quest:
        """Generate a meal quest."""
        quest_id = f"meal_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return Quest(
            quest_id=quest_id,
            quest_type=QuestType.MEAL,
            title="Feast Quest!",
            description=f"Time to refuel with adventure food!",
            difficulty=QuestDifficulty.EASY,
            reward=QuestReward(
                points=30,
                celebration_message="Yum! Your adventure fuel tank is full!",
            ),
            narrative_intro=(
                f"Every hero needs good fuel! Time for a {meal_type}. "
                f"{self.character_name} is getting hungry too!"
            ),
            narrative_completion=(
                "Delicious! Now we have energy for more adventures!"
            ),
            companion_encouragement=(
                "Remember to count your treasure coins (carbs)!"
            ),
        )
    
    def _generate_activity_quest(
        self,
        activity_type: str = "adventure",
        duration_minutes: int = 15,
        **kwargs
    ) -> Quest:
        """Generate an activity quest."""
        quest_id = f"active_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return Quest(
            quest_id=quest_id,
            quest_type=QuestType.ACTIVITY,
            title="Movement Adventure!",
            description=f"Time for a {duration_minutes}-minute {activity_type}!",
            difficulty=QuestDifficulty.MEDIUM,
            reward=QuestReward(
                points=40,
                celebration_message="Woohoo! What a great adventure! You're so strong!",
                special_animation="flying_celebration",
            ),
            narrative_intro=(
                f"Let's go on a {duration_minutes}-minute {activity_type}! "
                f"{self.character_name} can't wait to see what we discover!"
            ),
            narrative_completion=(
                "What an incredible adventure! Your hero muscles are getting stronger!"
            ),
            companion_encouragement=(
                f"{self.character_name} loves moving together with you!"
            ),
        )
    
    def _generate_rest_quest(
        self,
        rest_type: str = "calm break",
        **kwargs
    ) -> Quest:
        """Generate a rest quest."""
        quest_id = f"rest_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return Quest(
            quest_id=quest_id,
            quest_type=QuestType.REST,
            title="Cozy Cloud Break!",
            description="Time to rest and recharge like a wise hero!",
            difficulty=QuestDifficulty.EASY,
            reward=QuestReward(
                points=25,
                celebration_message="So peaceful! Even heroes need rest!",
            ),
            narrative_intro=(
                f"Even the mightiest heroes need rest! Let's find a {rest_type} spot "
                f"and recharge. {self.character_name} loves cozy breaks!"
            ),
            narrative_completion=(
                "Ahh, that was nice! Resting is part of being a great hero!"
            ),
            companion_encouragement=(
                f"{self.character_name} curls up beside you for the rest break!"
            ),
        )
    
    def _generate_generic_quest(
        self,
        quest_type: QuestType,
        title: str = "New Quest!",
        description: str = "A new adventure awaits!",
        **kwargs
    ) -> Quest:
        """Generate a generic quest."""
        quest_id = f"quest_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return Quest(
            quest_id=quest_id,
            quest_type=quest_type,
            title=title,
            description=description,
            reward=QuestReward(
                points=20,
                celebration_message="Quest complete! You're amazing!",
            ),
        )
    
    def complete_quest(self, quest_id: str) -> Optional[QuestReward]:
        """
        Mark a quest as completed.
        
        Args:
            quest_id: Quest to complete.
            
        Returns:
            QuestReward if completed, None if quest not found.
        """
        quest = self._active_quests.get(quest_id)
        if not quest:
            return None
        
        quest.status = QuestStatus.COMPLETED
        quest.completed_at = datetime.now()
        
        # Move to completed list
        del self._active_quests[quest_id]
        self._completed_quests.append(quest)
        
        return quest.reward
    
    def get_active_quests(self) -> List[Quest]:
        """Get all active quests."""
        # Clean up expired quests
        for quest_id, quest in list(self._active_quests.items()):
            if quest.is_expired():
                quest.status = QuestStatus.EXPIRED
                del self._active_quests[quest_id]
        
        return list(self._active_quests.values())
    
    def get_quest(self, quest_id: str) -> Optional[Quest]:
        """Get a specific quest by ID."""
        return self._active_quests.get(quest_id)
    
    def get_completion_stats(self) -> dict:
        """Get quest completion statistics."""
        completed = len(self._completed_quests)
        total_points = sum(q.reward.points for q in self._completed_quests)
        
        by_type = {}
        for quest in self._completed_quests:
            qt = quest.quest_type.value
            by_type[qt] = by_type.get(qt, 0) + 1
        
        return {
            "total_completed": completed,
            "total_points": total_points,
            "by_type": by_type,
            "active_count": len(self._active_quests),
        }
    
    def get_daily_summary(self) -> dict:
        """Get summary of today's quests."""
        today = datetime.now().date()
        
        completed_today = [
            q for q in self._completed_quests
            if q.completed_at and q.completed_at.date() == today
        ]
        
        points_today = sum(q.reward.points for q in completed_today)
        
        return {
            "completed_today": len(completed_today),
            "points_today": points_today,
            "active_quests": len(self._active_quests),
            "completed_types": [q.quest_type.value for q in completed_today],
        }
    
    def generate_daily_quests(self, care_plan: List[dict]) -> List[Quest]:
        """
        Generate daily quests from a care plan.
        
        Args:
            care_plan: List of care plan items for the day.
            
        Returns:
            List of generated quests.
        """
        quests = []
        
        for item in care_plan:
            item_type = item.get("type", "generic")
            
            if item_type == "medication":
                quest = self.create_quest(
                    QuestType.MEDICATION,
                    medication_name=item.get("name", "Power Potion"),
                    deadline_minutes=item.get("deadline_minutes", 30),
                )
            elif item_type == "check":
                quest = self.create_quest(
                    QuestType.MONITORING,
                    vital_type=item.get("vital", "fire level"),
                )
            elif item_type == "meal":
                quest = self.create_quest(
                    QuestType.MEAL,
                    meal_type=item.get("meal_type", "meal"),
                )
            elif item_type == "activity":
                quest = self.create_quest(
                    QuestType.ACTIVITY,
                    activity_type=item.get("activity", "adventure"),
                    duration_minutes=item.get("duration", 15),
                )
            else:
                continue
            
            quests.append(quest)
        
        return quests
