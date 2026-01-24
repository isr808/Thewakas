"""
Tests for the Companion Agent.
"""

import pytest
from play_protect.companion.agent import (
    CompanionAgent,
    ChildContext,
    CharacterConfig,
    CompanionMood,
)
from play_protect.companion.translator import (
    MedicalTranslator,
    MedicalAlert,
    AlertType,
    Urgency,
)


class TestCompanionAgent:
    """Tests for CompanionAgent."""
    
    def test_default_character_creation(self):
        """Test creating a companion with default character."""
        agent = CompanionAgent()
        
        assert agent.character.name == "Ember"
        assert "Power Potion" in agent.character.vocabulary.values()
        assert "playful" in agent.character.personality_traits
    
    def test_custom_character_creation(self):
        """Test creating a companion with custom character."""
        config = CharacterConfig(
            name="Willow",
            character_type=CharacterConfig.default_dragon().character_type,
            description="A forest spirit",
            vocabulary={"insulin": "Forest Elixir"},
            personality_traits=["gentle", "wise"],
        )
        
        agent = CompanionAgent(character_config=config)
        
        assert agent.character.name == "Willow"
        assert agent.character.vocabulary["insulin"] == "Forest Elixir"
    
    def test_system_prompt_generation(self):
        """Test system prompt includes context."""
        agent = CompanionAgent()
        context = ChildContext(
            name="Emma",
            age=7,
            condition="Type 1 Diabetes",
            glucose_level=120.0,
            glucose_trend="stable",
        )
        
        prompt = agent.build_system_prompt(context)
        
        assert "Emma" in prompt
        assert "7" in prompt
        assert "120" in prompt
        assert "Ember" in prompt
        assert "Power Potion" in prompt
    
    def test_glucose_status_classification(self):
        """Test glucose status is correctly classified."""
        agent = CompanionAgent()
        
        assert "low" in agent._get_glucose_status(65)
        assert "in range" in agent._get_glucose_status(120)
        assert "high" in agent._get_glucose_status(280)
    
    def test_escalation_detection_emergency(self):
        """Test emergency keywords trigger escalation."""
        agent = CompanionAgent()
        context = ChildContext(name="Emma", age=7, condition="T1D")
        
        level, reason = agent._detect_escalation_need("I can't wake up", context)
        
        assert level == "emergency"
        assert reason is not None
    
    def test_escalation_detection_urgent(self):
        """Test urgent keywords trigger escalation."""
        agent = CompanionAgent()
        context = ChildContext(name="Emma", age=7, condition="T1D")
        
        level, reason = agent._detect_escalation_need("I feel really dizzy", context)
        
        assert level == "urgent"
    
    def test_escalation_detection_glucose(self):
        """Test low glucose triggers escalation."""
        agent = CompanionAgent()
        context = ChildContext(
            name="Emma",
            age=7,
            condition="T1D",
            glucose_level=55.0,
        )
        
        level, reason = agent._detect_escalation_need("Hi", context)
        
        assert level == "urgent"
        assert "glucose" in reason.lower()
    
    def test_mood_determination(self):
        """Test mood is correctly determined."""
        agent = CompanionAgent()
        context = ChildContext(name="Emma", age=7, condition="T1D")
        
        # Sad message should trigger comforting mood
        mood = agent._determine_mood("I'm really sad", context, "none")
        assert mood == CompanionMood.COMFORTING
        
        # Happy message should trigger celebrating mood
        mood = agent._determine_mood("Yay I did it!", context, "none")
        assert mood == CompanionMood.CELEBRATING
        
        # Urgent situation should trigger calm authority
        mood = agent._determine_mood("Hi", context, "urgent")
        assert mood == CompanionMood.CALM_AUTHORITY
    
    def test_template_response_generation(self):
        """Test template responses are generated."""
        agent = CompanionAgent()
        context = ChildContext(name="Emma", age=7, condition="T1D")
        
        response = agent._generate_template_response(
            "Hello!",
            context,
            CompanionMood.PLAYFUL,
        )
        
        assert len(response) > 0
        assert "Emma" in response or "hero" in response
    
    def test_conversation_history(self):
        """Test conversation history is tracked."""
        agent = CompanionAgent()
        
        assert len(agent.conversation_history) == 0
        
        # Manually add to history (normally done via respond())
        agent._conversation_history.append({"role": "child", "message": "Hi"})
        
        assert len(agent.conversation_history) == 1
        
        agent.clear_conversation()
        assert len(agent.conversation_history) == 0


class TestMedicalTranslator:
    """Tests for MedicalTranslator."""
    
    def test_default_vocabulary(self):
        """Test default dragon vocabulary is loaded."""
        translator = MedicalTranslator()
        vocab = translator.get_vocabulary()
        
        assert vocab["insulin"] == "Power Potion"
        assert vocab["glucose"] == "fire level"
    
    def test_theme_vocabulary(self):
        """Test different themes have different vocabulary."""
        dragon = MedicalTranslator(theme="dragon")
        forest = MedicalTranslator(theme="forest")
        
        assert dragon.get_vocabulary()["insulin"] == "Power Potion"
        assert forest.get_vocabulary()["insulin"] == "Forest Elixir"
    
    def test_low_glucose_translation_critical(self):
        """Test critical low glucose alert translation."""
        translator = MedicalTranslator()
        
        alert = MedicalAlert(
            alert_type=AlertType.LOW_GLUCOSE,
            urgency=Urgency.CRITICAL,
            value=55,
            clinical_message="Hypoglycemia",
        )
        
        translated = translator.translate_alert(alert)
        
        assert "fire" in translated.narrative_message.lower()
        assert translated.character_emotion == "concerned_but_calm"
        assert translated.suggested_game == "breathing_exercise"
    
    def test_medication_translation(self):
        """Test medication reminder translation."""
        translator = MedicalTranslator()
        
        alert = MedicalAlert(
            alert_type=AlertType.MEDICATION_REMINDER,
            urgency=Urgency.MEDIUM,
            clinical_message="Medication due",
        )
        
        translated = translator.translate_alert(alert)
        
        assert "quest" in translated.action_as_quest.lower()
        assert translated.character_emotion == "excited"
    
    def test_glucose_reading_translation(self):
        """Test glucose reading to child-friendly text."""
        translator = MedicalTranslator()
        
        text = translator.translate_glucose_reading(
            value=120.0,
            trend="stable",
            child_age=8,
        )
        
        assert "120" in text
        assert "fire" in text.lower() or "perfect" in text.lower()
    
    def test_theme_change(self):
        """Test changing theme updates vocabulary."""
        translator = MedicalTranslator(theme="dragon")
        assert translator.get_vocabulary()["glucose"] == "fire level"
        
        translator.set_theme("space")
        assert translator.get_vocabulary()["glucose"] == "fuel levels"


class TestIntegration:
    """Integration tests for companion system."""
    
    @pytest.mark.asyncio
    async def test_full_response_flow(self):
        """Test complete response generation flow."""
        agent = CompanionAgent()
        context = ChildContext(
            name="Emma",
            age=7,
            condition="Type 1 Diabetes",
            glucose_level=72.0,
            glucose_trend="falling",
        )
        
        response = await agent.respond("I feel a bit tired", context)
        
        assert len(response.message) > 0
        assert response.mood is not None
        # Low glucose + tired should trigger escalation
        assert response.requires_parent_notification
    
    def test_translator_with_all_alert_types(self):
        """Test translator handles all alert types."""
        translator = MedicalTranslator()
        
        for alert_type in AlertType:
            alert = MedicalAlert(
                alert_type=alert_type,
                urgency=Urgency.MEDIUM,
            )
            
            translated = translator.translate_alert(alert)
            
            assert translated.narrative_message is not None
            assert len(translated.narrative_message) > 0
