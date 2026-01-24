"""
Narrative Engine

Manages the ongoing story that makes health management an adventure.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum


class ChapterStatus(Enum):
    """Status of a story chapter."""
    LOCKED = "locked"
    AVAILABLE = "available"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


@dataclass
class Chapter:
    """A chapter in the ongoing story."""
    chapter_id: str
    title: str
    description: str
    status: ChapterStatus = ChapterStatus.LOCKED
    
    # Unlock requirements
    required_quests: List[str] = field(default_factory=list)
    required_days_active: int = 0
    required_compliance_percent: float = 0.0
    
    # Content
    intro_text: str = ""
    scenes: List[str] = field(default_factory=list)
    conclusion_text: str = ""
    
    # Rewards
    reward_points: int = 0
    reward_badge: Optional[str] = None
    unlocks_chapter: Optional[str] = None


@dataclass
class StoryState:
    """Current state of the child's story progression."""
    current_chapter: str = "chapter_1"
    completed_chapters: List[str] = field(default_factory=list)
    total_points: int = 0
    badges: List[str] = field(default_factory=list)
    days_active: int = 0
    
    # Progress tracking
    quests_completed: int = 0
    current_streak: int = 0
    longest_streak: int = 0
    
    # Last activity
    last_interaction: Optional[datetime] = None


class StoryEngine:
    """
    Manages the narrative layer of Play-Protect.
    
    The story engine creates an ongoing adventure narrative that:
    - Unlocks new chapters based on health management progress
    - Provides context and meaning to daily health tasks
    - Celebrates achievements and milestones
    - Maintains engagement over long-term care
    """
    
    def __init__(self, character_theme: str = "dragon"):
        """
        Initialize the story engine.
        
        Args:
            character_theme: Theme for story content (dragon, forest, space, ocean).
        """
        self.theme = character_theme
        self._chapters: Dict[str, Chapter] = {}
        self._state = StoryState()
        
        # Load default chapters
        self._load_default_chapters()
    
    def _load_default_chapters(self):
        """Load default story chapters based on theme."""
        if self.theme == "dragon":
            self._load_dragon_chapters()
        # Add other themes as needed
    
    def _load_dragon_chapters(self):
        """Load dragon-themed story chapters."""
        chapters = [
            Chapter(
                chapter_id="chapter_1",
                title="The Dragon's Awakening",
                description="Begin your journey with Ember the Dragon",
                status=ChapterStatus.AVAILABLE,
                intro_text=(
                    "In a magical realm where dragons and heroes work together, "
                    "a special dragon named Ember has been waiting for a hero just like you. "
                    "Ember's flame burns bright, but it needs a keeper—someone brave and special "
                    "to help tend the fire and go on amazing adventures together."
                ),
                scenes=[
                    "Ember hatches from a golden egg",
                    "The hero (you!) discovers Ember in the enchanted garden",
                    "Ember explains the importance of keeping the fire balanced",
                    "First flight together over the village",
                ],
                conclusion_text=(
                    "And so begins the greatest adventure of all—a friendship "
                    "between a young hero and a magical dragon. Together, you will "
                    "face challenges, celebrate victories, and learn that the most "
                    "important fire to tend is the one within."
                ),
                reward_points=100,
                reward_badge="dragon_friend",
                unlocks_chapter="chapter_2",
            ),
            Chapter(
                chapter_id="chapter_2",
                title="The Village of Helpers",
                description="Meet the villagers who help tend the fire",
                status=ChapterStatus.LOCKED,
                required_quests=["morning_check_5", "power_up_3"],
                intro_text=(
                    "Ember takes you to the Village of Helpers, where friendly "
                    "villagers work together to keep all the dragons' fires burning bright."
                ),
                scenes=[
                    "Meeting the Potion Maker (learns about power potions)",
                    "Visiting the Fire Watchers (learns about checking levels)",
                    "The Feast Hall (learns about adventure fuel/meals)",
                    "The Training Grounds (learns about activity)",
                ],
                conclusion_text=(
                    "You realize that keeping your fire balanced isn't something "
                    "you do alone—you have a whole village of helpers!"
                ),
                reward_points=150,
                reward_badge="village_friend",
                unlocks_chapter="chapter_3",
            ),
            Chapter(
                chapter_id="chapter_3",
                title="The Crystal Cave",
                description="Discover the magic crystal that watches over you",
                status=ChapterStatus.LOCKED,
                required_days_active=7,
                intro_text=(
                    "Deep in the Sparkle Mountains lies a cave full of magical crystals. "
                    "Ember heard that one special crystal chose YOU to be its keeper."
                ),
                scenes=[
                    "Journey to the Sparkle Mountains",
                    "Entering the Crystal Cave",
                    "The Magic Crystal bonds with the hero",
                    "Learning to read the crystal's glow",
                ],
                conclusion_text=(
                    "The magic crystal becomes part of your adventure gear—always "
                    "glowing to tell you how your fire is doing!"
                ),
                reward_points=200,
                reward_badge="crystal_keeper",
                unlocks_chapter="chapter_4",
            ),
            Chapter(
                chapter_id="chapter_4",
                title="The Dim Fire Challenge",
                description="Learn what to do when the fire gets dim",
                status=ChapterStatus.LOCKED,
                required_compliance_percent=80.0,
                intro_text=(
                    "One day, Ember's fire starts to flicker and dim. "
                    "But you know just what to do!"
                ),
                scenes=[
                    "Ember feels tired and sleepy",
                    "Checking the magic crystal",
                    "Finding adventure fuel together",
                    "The fire brightens again!",
                ],
                conclusion_text=(
                    "You learned that when the fire gets dim, adventure fuel "
                    "brings it back. You're becoming a true Fire Keeper!"
                ),
                reward_points=250,
                reward_badge="fire_keeper_bronze",
                unlocks_chapter="chapter_5",
            ),
            Chapter(
                chapter_id="chapter_5",
                title="The Too-Hot Fire",
                description="Learn what to do when the fire burns too bright",
                status=ChapterStatus.LOCKED,
                required_quests=["handled_low_1"],
                intro_text=(
                    "After a big feast, Ember's fire is burning SO bright that "
                    "it's getting a little too hot. Time to learn a new skill!"
                ),
                scenes=[
                    "The fire starts to crackle and spark",
                    "Using a cooling Power Potion",
                    "Going for a calming flight",
                    "The fire settles to the perfect temperature",
                ],
                conclusion_text=(
                    "Now you know how to handle a fire that's too hot AND too dim. "
                    "You're a true Fire Keeper Master!"
                ),
                reward_points=300,
                reward_badge="fire_keeper_silver",
                unlocks_chapter="chapter_6",
            ),
        ]
        
        for chapter in chapters:
            self._chapters[chapter.chapter_id] = chapter
    
    def get_current_chapter(self) -> Chapter:
        """Get the current active chapter."""
        return self._chapters.get(
            self._state.current_chapter,
            self._chapters.get("chapter_1")
        )
    
    def check_chapter_unlock(self, chapter_id: str) -> tuple[bool, str]:
        """
        Check if a chapter can be unlocked.
        
        Args:
            chapter_id: Chapter to check.
            
        Returns:
            Tuple of (can_unlock, reason).
        """
        chapter = self._chapters.get(chapter_id)
        if not chapter:
            return False, "Chapter not found"
        
        if chapter.status != ChapterStatus.LOCKED:
            return False, "Chapter already unlocked"
        
        # Check required quests
        # In production, would check quest completion records
        
        # Check days active
        if chapter.required_days_active > 0:
            if self._state.days_active < chapter.required_days_active:
                return False, f"Need {chapter.required_days_active} active days"
        
        # Check compliance
        if chapter.required_compliance_percent > 0:
            # Would check actual compliance records
            pass
        
        return True, "Ready to unlock!"
    
    def unlock_chapter(self, chapter_id: str) -> bool:
        """
        Unlock a chapter.
        
        Args:
            chapter_id: Chapter to unlock.
            
        Returns:
            True if unlocked successfully.
        """
        can_unlock, _ = self.check_chapter_unlock(chapter_id)
        if not can_unlock:
            return False
        
        chapter = self._chapters[chapter_id]
        chapter.status = ChapterStatus.AVAILABLE
        return True
    
    def complete_chapter(self, chapter_id: str) -> dict:
        """
        Mark a chapter as completed and process rewards.
        
        Args:
            chapter_id: Chapter to complete.
            
        Returns:
            Dict with rewards earned.
        """
        chapter = self._chapters.get(chapter_id)
        if not chapter:
            return {}
        
        chapter.status = ChapterStatus.COMPLETED
        self._state.completed_chapters.append(chapter_id)
        
        # Award points
        self._state.total_points += chapter.reward_points
        
        # Award badge
        if chapter.reward_badge:
            self._state.badges.append(chapter.reward_badge)
        
        # Unlock next chapter
        if chapter.unlocks_chapter:
            self.unlock_chapter(chapter.unlocks_chapter)
            self._state.current_chapter = chapter.unlocks_chapter
        
        return {
            "points_earned": chapter.reward_points,
            "badge_earned": chapter.reward_badge,
            "next_chapter": chapter.unlocks_chapter,
        }
    
    def get_story_progress(self) -> dict:
        """Get current story progress summary."""
        total_chapters = len(self._chapters)
        completed = len(self._state.completed_chapters)
        
        return {
            "current_chapter": self._state.current_chapter,
            "chapters_completed": completed,
            "total_chapters": total_chapters,
            "progress_percent": round(completed / total_chapters * 100, 1),
            "total_points": self._state.total_points,
            "badges": self._state.badges,
            "days_active": self._state.days_active,
            "current_streak": self._state.current_streak,
        }
    
    def get_intro_for_chapter(self, chapter_id: str) -> str:
        """Get the intro text for a chapter."""
        chapter = self._chapters.get(chapter_id)
        if chapter:
            return chapter.intro_text
        return "Your adventure continues..."
    
    def record_daily_activity(self):
        """Record that the child was active today."""
        today = datetime.now().date()
        
        if self._state.last_interaction:
            last_date = self._state.last_interaction.date()
            days_diff = (today - last_date).days
            
            if days_diff == 1:
                self._state.current_streak += 1
                if self._state.current_streak > self._state.longest_streak:
                    self._state.longest_streak = self._state.current_streak
            elif days_diff > 1:
                self._state.current_streak = 1
        else:
            self._state.current_streak = 1
        
        self._state.days_active += 1
        self._state.last_interaction = datetime.now()
    
    @property
    def state(self) -> StoryState:
        """Get current story state."""
        return self._state
    
    def set_state(self, state: StoryState):
        """Set story state (for loading saved progress)."""
        self._state = state
