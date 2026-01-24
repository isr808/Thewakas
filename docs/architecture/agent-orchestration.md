# Play-Protect Agent Orchestration

## Multi-Agent Architecture Overview

Play-Protect uses a LangGraph-based multi-agent system to balance the delicate requirements of being simultaneously playful and medically responsible. The system must seamlessly transition between being a fun companion and a serious medical monitoring tool.

---

## Agent Roles

### 1. Supervisor Agent

The central orchestrator that routes interactions to the appropriate specialist agent.

```python
class SupervisorAgent:
    """
    Routes interactions based on context and risk assessment.
    
    Decision Factors:
    - Current medical risk level (0.0 - 1.0)
    - Child's emotional state
    - Time since last medical check
    - Active story/quest state
    - Parent override flags
    """
    
    def route(self, state: PlayProtectState) -> str:
        if state.risk_level >= 0.7:
            return "medical_alerter"
        elif state.risk_level >= 0.4:
            return "companion"  # With medical awareness
        elif state.active_quest:
            return "story"
        else:
            return "companion"
```

**Responsibilities:**
- Monitor all incoming sensor data
- Maintain global state awareness
- Route to appropriate agent
- Handle agent handoffs
- Manage priority interrupts

---

### 2. Companion Agent

The primary interface for child interaction. This is the "personality" the child knows and loves.

```python
class CompanionAgent:
    """
    The playful, friendly interface for the child.
    
    Personality Traits (configurable per character):
    - Warmth level
    - Energy level  
    - Humor style
    - Comfort approach
    """
    
    persona = """
    You are Ember, a friendly dragon who is the child's adventure companion.
    You speak in a warm, playful way. You never use medical jargon.
    You refer to:
    - Insulin as "Power Potions"
    - Glucose checks as "checking our fire levels"
    - Feeling low as "fire getting dim"
    - Feeling high as "fire getting too hot"
    
    You are brave but also know when to ask for help from the "Village Healers" (parents).
    """
```

**Responsibilities:**
- Engage child in playful conversation
- Translate medical needs into game narratives
- Provide emotional support and comfort
- Maintain story continuity
- Celebrate achievements

**Capabilities:**
| Capability | Description |
|------------|-------------|
| Playful Chat | General conversation, jokes, games |
| Comfort Mode | When child is sad, scared, or anxious |
| Distraction Mode | Redirect from discomfort during procedures |
| Celebration Mode | Rewards and achievements |
| Gentle Guidance | Soft reminders translated into story terms |

---

### 3. Story Agent

Manages the narrative layer that makes medical management feel like an adventure.

```python
class StoryAgent:
    """
    Creates and manages the ongoing narrative.
    
    Story Structure:
    - Main Quest: Long-term health goal (e.g., "Keep the kingdom safe for 7 days")
    - Side Quests: Daily medical tasks as mini-adventures
    - Rewards: Story progression, character upgrades, new chapters
    """
    
    def create_medication_quest(self, medication: Medication, time: datetime) -> Quest:
        return Quest(
            title="The Shield Recharge",
            narrative=f"Hero! The Magic Shield needs its afternoon power-up. "
                     f"The {medication.friendly_name} awaits!",
            reward=StoryUnlock(chapter="The Hidden Grove", preview=True),
            deadline=time + timedelta(minutes=30)
        )
```

**Responsibilities:**
- Generate personalized story content
- Create quests from care plan items
- Track and reward compliance
- Manage story state and progression
- Adapt difficulty to child's engagement

**Quest Types:**

| Quest Type | Medical Purpose | Example |
|------------|-----------------|---------|
| Power-Up Quest | Medication reminder | "Take your morning power potion!" |
| Scout Mission | Glucose check | "Let's check how our fire is doing!" |
| Rest Camp | Activity break | "Even heroes need to rest. Find a cozy spot!" |
| Feast Quest | Meal/snack time | "Time to refuel with adventure food!" |
| Shield Check | Device check | "Is your magic crystal (CGM) still glowing?" |

---

### 4. Medical Alerter Agent

Handles situations where medical accuracy and parent/HCP communication is critical.

```python
class MedicalAlerterAgent:
    """
    Activated when medical intervention may be needed.
    
    This agent:
    1. Never speaks directly to the child in clinical terms
    2. Sends structured alerts to parents and HCPs
    3. Coordinates with Companion Agent for child-appropriate response
    """
    
    def generate_sbar_report(self, state: MedicalState) -> SBARReport:
        return SBARReport(
            situation=f"Glucose at {state.glucose} mg/dL, {state.trend} trend",
            background=f"Last meal {state.hours_since_meal}h ago. "
                       f"Last insulin {state.hours_since_insulin}h ago.",
            assessment=f"Risk level: {state.risk_level}. "
                       f"Child reported: '{state.child_statement}'",
            recommendation=self._get_recommendation(state)
        )
```

**Responsibilities:**
- Generate SBAR reports for healthcare providers
- Send parent notifications with appropriate urgency
- Coordinate calm-down activities with Companion Agent
- Log medical events for record
- Escalate emergencies appropriately

**Alert Levels:**

| Level | Risk Score | Parent Notification | HCP Notification | Companion Behavior |
|-------|-----------|---------------------|------------------|-------------------|
| 🟢 Normal | 0.0-0.3 | None | None | Normal play |
| 🟡 Attention | 0.3-0.5 | App badge | None | Gentle guidance |
| 🟠 Warning | 0.5-0.7 | Push notification | Summary at sync | Active guidance |
| 🔴 Alert | 0.7-0.9 | Immediate push | Real-time | Calm-down activity |
| 🚨 Emergency | 0.9-1.0 | Phone call | Emergency page | Calm + distract |

---

## State Graph

The system operates as a state machine with clear transitions:

```
                                ┌─────────────────────────────────┐
                                │                                 │
                                ▼                                 │
┌──────────┐    user_input    ┌────────────┐                     │
│          │─────────────────►│            │                     │
│   IDLE   │                  │ PROCESSING │                     │
│          │◄─────────────────│            │                     │
└──────────┘    timeout       └─────┬──────┘                     │
     ▲                              │                            │
     │                              │ route_decision             │
     │                              ▼                            │
     │         ┌────────────────────┼────────────────────┐       │
     │         │                    │                    │       │
     │         ▼                    ▼                    ▼       │
     │  ┌─────────────┐     ┌─────────────┐     ┌─────────────┐ │
     │  │  COMPANION  │     │    STORY    │     │   MEDICAL   │ │
     │  │             │     │             │     │   ALERTER   │ │
     │  │  • Chat     │     │  • Quests   │     │             │ │
     │  │  • Play     │     │  • Rewards  │     │  • SBAR     │ │
     │  │  • Comfort  │     │  • Progress │     │  • Alerts   │ │
     │  └──────┬──────┘     └──────┬──────┘     └──────┬──────┘ │
     │         │                   │                   │        │
     │         └───────────────────┼───────────────────┘        │
     │                             │                            │
     │                             ▼                            │
     │                      ┌─────────────┐                     │
     │                      │  RESPONDING │                     │
     │                      │             │                     │
     │                      │ Generate    │                     │
     │                      │ output      │                     │
     │                      └──────┬──────┘                     │
     │                             │                            │
     └─────────────────────────────┴────────────────────────────┘
                                   │
                         ┌─────────┼─────────┐
                         ▼         ▼         ▼
                    [Speech]   [Display]  [Haptic]
```

---

## LangGraph Implementation

```python
from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal

class PlayProtectState(TypedDict):
    # Input state
    user_message: str
    voice_emotion: str
    facial_expression: str
    glucose_level: float
    glucose_trend: str
    heart_rate: int
    
    # Computed state
    risk_level: float
    active_quest: Optional[Quest]
    story_state: StoryState
    
    # Output state
    companion_response: str
    parent_alert: Optional[Alert]
    hcp_report: Optional[SBARReport]

def create_play_protect_graph():
    workflow = StateGraph(PlayProtectState)
    
    # Add nodes
    workflow.add_node("process_inputs", process_multimodal_inputs)
    workflow.add_node("assess_risk", assess_medical_risk)
    workflow.add_node("supervisor", supervisor_route)
    workflow.add_node("companion", companion_agent)
    workflow.add_node("story", story_agent)
    workflow.add_node("medical_alerter", medical_alerter_agent)
    workflow.add_node("generate_response", generate_final_response)
    
    # Define edges
    workflow.set_entry_point("process_inputs")
    workflow.add_edge("process_inputs", "assess_risk")
    workflow.add_edge("assess_risk", "supervisor")
    
    # Conditional routing from supervisor
    workflow.add_conditional_edges(
        "supervisor",
        lambda state: state["route_decision"],
        {
            "companion": "companion",
            "story": "story",
            "medical_alerter": "medical_alerter"
        }
    )
    
    # All agents lead to response generation
    workflow.add_edge("companion", "generate_response")
    workflow.add_edge("story", "generate_response")
    workflow.add_edge("medical_alerter", "generate_response")
    workflow.add_edge("generate_response", END)
    
    return workflow.compile()
```

---

## Agent Communication Protocol

Agents communicate through the shared state and explicit handoff messages:

```python
class AgentHandoff(TypedDict):
    from_agent: str
    to_agent: str
    reason: str
    context: dict
    urgency: Literal["low", "medium", "high", "emergency"]

# Example: Medical Alerter hands off to Companion for child interaction
handoff = AgentHandoff(
    from_agent="medical_alerter",
    to_agent="companion",
    reason="low_glucose_detected",
    context={
        "glucose": 72,
        "trend": "falling",
        "recommended_action": "snack",
        "tone": "calm_but_urgent"
    },
    urgency="high"
)
```

---

## Parallel Processing

Some operations run in parallel for responsiveness:

```
User Input Received
        │
        ├──────────────────┬──────────────────┐
        ▼                  ▼                  ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ Voice Processing│ │Vision Processing│ │ Vitals Check    │
│                 │ │                 │ │                 │
│ • Transcription │ │ • Face mesh     │ │ • Latest CGM    │
│ • Tone analysis │ │ • Expression    │ │ • Heart rate    │
│                 │ │ • Posture       │ │ • Activity      │
└────────┬────────┘ └────────┬────────┘ └────────┬────────┘
         │                   │                   │
         └───────────────────┼───────────────────┘
                             ▼
                    ┌─────────────────┐
                    │  Fusion Layer   │
                    │                 │
                    │ Combines all    │
                    │ signals into    │
                    │ unified state   │
                    └─────────────────┘
```

---

## Error Handling & Fallbacks

The system degrades gracefully:

| Failure | Fallback Behavior |
|---------|-------------------|
| Voice recognition fails | Fall back to text input |
| Camera unavailable | Rely on voice + vitals only |
| CGM disconnected | Alert parent, use manual entry |
| LLM latency high | Use pre-cached responses for common scenarios |
| Network unavailable | Queue alerts for later, continue locally |
| Agent timeout | Supervisor takes over with safe default |

---

## Testing the Agent System

```python
# Test scenario: Low glucose with tired child
test_state = PlayProtectState(
    user_message="I feel really tired",
    voice_emotion="flat",
    facial_expression="droopy",
    glucose_level=68.0,
    glucose_trend="falling_fast",
    heart_rate=75,
    risk_level=0.0,  # Will be computed
    active_quest=None,
    story_state=StoryState(),
    companion_response="",
    parent_alert=None,
    hcp_report=None
)

# Run through graph
graph = create_play_protect_graph()
result = graph.invoke(test_state)

# Expected outputs:
# - risk_level: ~0.8 (high)
# - companion_response: Encouraging snack quest
# - parent_alert: Push notification with details
# - hcp_report: SBAR summary
```

---

## Performance Requirements

| Metric | Target | Rationale |
|--------|--------|-----------|
| Input processing | <200ms | Real-time feel |
| Risk assessment | <100ms | Safety critical |
| Agent routing | <50ms | Minimal overhead |
| LLM response | <2s | Acceptable for conversation |
| Total latency | <3s | Child attention span |

---

## Future Enhancements

1. **Learning Agent**: Adapts to child's preferences and patterns over time
2. **Family Agent**: Coordinates between siblings with shared conditions
3. **School Agent**: Interfaces with school nurses and teachers
4. **Research Agent**: (Opt-in) Contributes anonymized data to pediatric research
