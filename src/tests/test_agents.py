"""
Tests for the Multi-Agent Orchestration System.
"""

import pytest
from play_protect.agents.graph import (
    create_play_protect_graph,
    PlayProtectState,
    process_inputs,
    assess_risk,
    supervisor_route,
    process_interaction,
)
from play_protect.agents.supervisor import (
    SupervisorAgent,
    SupervisorContext,
    RouteDecision,
)
from play_protect.agents.medical_alerter import (
    MedicalAlerterAgent,
    MedicalContext,
    AlertLevel,
)


class TestSupervisorAgent:
    """Tests for SupervisorAgent."""
    
    def test_high_risk_routes_to_medical(self):
        """Test high risk level routes to medical alerter."""
        supervisor = SupervisorAgent()
        context = SupervisorContext(
            risk_level=0.8,
            glucose_level=55.0,
            glucose_trend="falling_fast",
            hours_since_medication=3.0,
            detected_emotion="distressed",
            engagement_level="low",
            active_quest=None,
            quest_deadline_minutes=None,
            user_message="I feel really bad",
            message_intent=None,
        )
        
        decision = supervisor.route(context)
        
        assert decision == RouteDecision.MEDICAL_ALERTER
    
    def test_moderate_risk_routes_to_companion(self):
        """Test moderate risk routes to companion."""
        supervisor = SupervisorAgent()
        context = SupervisorContext(
            risk_level=0.5,
            glucose_level=75.0,
            glucose_trend="falling",
            hours_since_medication=2.0,
            detected_emotion="neutral",
            engagement_level="medium",
            active_quest=None,
            quest_deadline_minutes=None,
            user_message="Hello",
            message_intent=None,
        )
        
        decision = supervisor.route(context)
        
        assert decision == RouteDecision.COMPANION
    
    def test_active_quest_routes_to_story(self):
        """Test active quest routes to story agent."""
        supervisor = SupervisorAgent()
        context = SupervisorContext(
            risk_level=0.1,
            glucose_level=120.0,
            glucose_trend="stable",
            hours_since_medication=1.0,
            detected_emotion="happy",
            engagement_level="high",
            active_quest="Power-Up Quest",
            quest_deadline_minutes=10.0,
            user_message="What happens next in the story?",
            message_intent="story",
        )
        
        decision = supervisor.route(context)
        
        assert decision == RouteDecision.STORY
    
    def test_urgent_message_routes_to_medical(self):
        """Test urgent message content triggers medical routing."""
        supervisor = SupervisorAgent()
        context = SupervisorContext(
            risk_level=0.2,  # Low risk but urgent message
            glucose_level=120.0,
            glucose_trend="stable",
            hours_since_medication=1.0,
            detected_emotion="neutral",
            engagement_level="medium",
            active_quest=None,
            quest_deadline_minutes=None,
            user_message="I feel really dizzy and shaky",
            message_intent=None,
        )
        
        decision = supervisor.route(context)
        
        assert decision == RouteDecision.MEDICAL_ALERTER
    
    def test_risk_calculation(self):
        """Test risk level calculation from signals."""
        supervisor = SupervisorAgent()
        
        # Low glucose should increase risk
        risk = supervisor.calculate_risk_level(
            glucose=65,
            glucose_trend="falling",
            detected_emotion="tired",
            activity_level="low",
            hours_since_meal=3.0,
        )
        
        assert risk >= 0.5  # Should be elevated
        
        # Normal values should have low risk
        risk = supervisor.calculate_risk_level(
            glucose=120,
            glucose_trend="stable",
            detected_emotion="happy",
            activity_level="medium",
            hours_since_meal=1.0,
        )
        
        assert risk < 0.3
    
    def test_route_history(self):
        """Test routing decisions are logged."""
        supervisor = SupervisorAgent()
        context = SupervisorContext(
            risk_level=0.1,
            glucose_level=120.0,
            glucose_trend="stable",
            hours_since_medication=1.0,
            detected_emotion="happy",
            engagement_level="high",
            active_quest=None,
            quest_deadline_minutes=None,
            user_message="Hi!",
            message_intent=None,
        )
        
        supervisor.route(context)
        
        history = supervisor.get_route_history()
        assert len(history) == 1
        assert history[0]["decision"] == RouteDecision.COMPANION


class TestMedicalAlerterAgent:
    """Tests for MedicalAlerterAgent."""
    
    def test_emergency_alert_generation(self):
        """Test emergency alert is generated for critical glucose."""
        alerter = MedicalAlerterAgent()
        context = MedicalContext(
            child_name="Emma",
            child_age=7,
            condition="Type 1 Diabetes",
            glucose_level=50.0,
            glucose_trend="falling_fast",
            child_statement="I feel really weird",
        )
        
        output = alerter.process(context, risk_level=0.9)
        
        assert output.alert.level == AlertLevel.EMERGENCY
        assert output.should_notify_parent
        assert output.should_notify_hcp
        assert output.alert.sbar_report is not None
    
    def test_urgent_alert_generation(self):
        """Test urgent alert for low glucose."""
        alerter = MedicalAlerterAgent()
        context = MedicalContext(
            child_name="Emma",
            child_age=7,
            condition="Type 1 Diabetes",
            glucose_level=65.0,
            glucose_trend="falling",
        )
        
        output = alerter.process(context, risk_level=0.75)
        
        assert output.alert.level == AlertLevel.URGENT
        assert output.should_notify_parent
        assert "snack" in output.alert.recommended_action.lower() or "glucose" in output.alert.recommended_action.lower()
    
    def test_sbar_report_content(self):
        """Test SBAR report contains required sections."""
        alerter = MedicalAlerterAgent()
        context = MedicalContext(
            child_name="Emma",
            child_age=7,
            condition="Type 1 Diabetes",
            glucose_level=60.0,
            glucose_trend="falling",
            hours_since_meal=3.0,
            child_statement="I'm tired",
        )
        
        output = alerter.process(context, risk_level=0.8)
        report = output.alert.sbar_report
        
        assert report is not None
        assert "60" in report.situation
        assert "meal" in report.background.lower()
        assert len(report.recommendation) > 0
    
    def test_companion_guidance_provided(self):
        """Test companion guidance is included in output."""
        alerter = MedicalAlerterAgent()
        context = MedicalContext(
            child_name="Emma",
            child_age=7,
            condition="Type 1 Diabetes",
            glucose_level=70.0,
            glucose_trend="stable",
        )
        
        output = alerter.process(context, risk_level=0.5)
        
        assert len(output.companion_instructions) > 0
    
    def test_high_glucose_alert(self):
        """Test alert for high glucose."""
        alerter = MedicalAlerterAgent()
        context = MedicalContext(
            child_name="Emma",
            child_age=7,
            condition="Type 1 Diabetes",
            glucose_level=300.0,
            glucose_trend="rising",
        )
        
        output = alerter.process(context, risk_level=0.6)
        
        assert output.alert.level in [AlertLevel.WARNING, AlertLevel.URGENT]
        assert "ketone" in output.alert.recommended_action.lower() or "correction" in output.alert.recommended_action.lower()


class TestAgentGraph:
    """Tests for the agent graph orchestration."""
    
    def test_graph_creation(self):
        """Test graph is created successfully."""
        graph = create_play_protect_graph()
        
        assert graph is not None
        assert callable(graph)
    
    def test_process_inputs(self):
        """Test input processing fuses signals."""
        state = PlayProtectState(
            voice_emotion="tired",
            facial_expression="neutral",
        )
        
        result = process_inputs(state)
        
        # Tired should take priority over neutral
        assert result.detected_emotion == "tired"
    
    def test_assess_risk(self):
        """Test risk assessment calculates score."""
        state = PlayProtectState(
            glucose_level=65.0,
            glucose_trend="falling",
            detected_emotion="tired",
        )
        
        result = assess_risk(state)
        
        assert result.risk_level > 0.5
    
    def test_supervisor_route(self):
        """Test supervisor routing."""
        state = PlayProtectState(
            risk_level=0.8,
            user_message="I feel bad",
        )
        
        result = supervisor_route(state)
        
        assert result.route_decision == "medical_alerter"
    
    def test_full_graph_run(self):
        """Test complete graph execution."""
        graph = create_play_protect_graph()
        
        state = PlayProtectState(
            user_message="Hi, how are you?",
            child_name="Emma",
            child_age=7,
            glucose_level=120.0,
            glucose_trend="stable",
        )
        
        result = graph(state)
        
        assert len(result.companion_response) > 0
        assert result.route_decision in ["companion", "story", "medical_alerter"]
        assert len(result.processing_log) > 0
    
    def test_process_interaction_helper(self):
        """Test the helper function for quick interaction processing."""
        result = process_interaction(
            message="Hello!",
            child_name="Emma",
            glucose=120.0,
            glucose_trend="stable",
        )
        
        assert "response" in result
        assert "risk_level" in result
        assert "route" in result
        assert len(result["response"]) > 0
    
    def test_graph_with_high_risk(self):
        """Test graph handles high risk scenarios."""
        graph = create_play_protect_graph()
        
        state = PlayProtectState(
            user_message="I feel really dizzy and weird",
            child_name="Emma",
            child_age=7,
            glucose_level=55.0,
            glucose_trend="falling_fast",
        )
        
        result = graph(state)
        
        assert result.route_decision == "medical_alerter"
        assert result.parent_alert is not None
