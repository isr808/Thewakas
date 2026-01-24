# Play-Protect: Pediatric Chronic-Care Companion

> **Transforming Medical Management into Acts of Play**

![Version](https://img.shields.io/badge/version-0.1.0-blue)
![Python](https://img.shields.io/badge/python-3.11+-green)
![License](https://img.shields.io/badge/license-Apache%202.0-orange)

## The Vision

In 2026, we move away from "health dashboards" toward **Digital Twin Companions.** Play-Protect is an Agentic AI that lives within a child's world—whether as a smart plush toy, an AR character, or a tablet-based "pet"—acting as the interface between the child's body and their care plan.

### Why Play-Protect?

This concept addresses **Medical Trauma**—something often overlooked in standard healthcare apps. For a child, a "glucose monitor" is a reminder that they are different or "sick." Play-Protect flips the script by turning medical management into an act of play.

---

## Core Innovation: Child-Centric NLP

The AI doesn't just "talk"; it **translates.** It uses a specialized Large Language Model fine-tuned on pediatric psychology to convert scary clinical data into narrative-driven interactions.

### The Translation Example

| Traditional Alert | Play-Protect Translation |
|-------------------|-------------------------|
| "Blood sugar is 250 mg/dL - Administer Insulin" | "Hey buddy, my fire is getting a little too hot! Let's take a 'Power Potion' (insulin) so we can keep flying together." |
| "Heart rate elevated - Rest recommended" | "Whoa! We've been adventuring so fast! Let's find a cozy cloud to rest on together." |
| "Medication reminder: 2pm dose" | "Quest Alert! The Magic Shield needs recharging. Ready to power up, hero?" |

### The Feedback Loop

The AI uses the child's natural language to assess symptoms. If the child says "I'm tired," the AI analyzes tone and context to determine if it's "play-tired" or "hypoglycemic-tired."

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                     PLAY-PROTECT ECOSYSTEM                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐          │
│  │   Smart Toy  │    │  AR Character │   │  Tablet Pet  │          │
│  │  (Physical)  │    │   (Visual)   │    │   (Digital)  │          │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘          │
│         │                   │                   │                   │
│         └───────────────────┼───────────────────┘                   │
│                             ▼                                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                  EDGE PROCESSING LAYER                        │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────────────────┐  │  │
│  │  │  TinyML    │  │  OpenCV/   │  │   On-Device LLM        │  │  │
│  │  │  Vitals    │  │  MediaPipe │  │   (Quantized 7B)       │  │  │
│  │  └────────────┘  └────────────┘  └────────────────────────┘  │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                             │                                       │
│                             ▼                                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                 MULTI-AGENT ORCHESTRATION                     │  │
│  │  ┌─────────────┐  ┌──────────────┐  ┌────────────────────┐   │  │
│  │  │  Companion  │◄─┤  Supervisor  ├─►│  Medical Alerter   │   │  │
│  │  │   Agent     │  │    Agent     │  │     Agent          │   │  │
│  │  └─────────────┘  └──────────────┘  └────────────────────┘   │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                             │                                       │
│         ┌───────────────────┼───────────────────┐                   │
│         ▼                   ▼                   ▼                   │
│  ┌────────────┐      ┌────────────┐      ┌────────────┐            │
│  │  Parent    │      │ Pediatric  │      │  Story/    │            │
│  │  App       │      │  Portal    │      │  Progress  │            │
│  └────────────┘      └────────────┘      └────────────┘            │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Human-Centered Design Pillars

| Feature | Human Impact |
|---------|--------------|
| **Identity Preservation** | The child is the "Hero" of a story, not a "Patient" with a condition. This reduces long-term medical anxiety. |
| **Privacy (Edge-First)** | All voice and video processing happens on the local device using TinyML. No sensitive images/audio of the child ever leave the home. |
| **Frictionless Compliance** | Turns "taking meds" into "quest rewards." The AI tracks compliance and unlocks new story chapters once medicine is taken. |

---

## Technical Stack

### Core Technologies

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Edge Vision** | MediaPipe / OpenCV | Facial expression & posture analysis on-device |
| **Language Model** | Llama-3 / Mistral (7B quantized) | Child Life Specialist persona interactions |
| **Agent Framework** | LangGraph | Multi-agent orchestration & state management |
| **Voice Processing** | Whisper (local) | On-device speech recognition |
| **Wearable Integration** | BLE / Health APIs | CGM, heart rate, activity data |

### Privacy Architecture

```
┌─────────────────────────────────────────┐
│         EDGE DEVICE (Home)              │
│  ┌─────────────────────────────────┐   │
│  │  All Processing Happens Here    │   │
│  │  • Voice → Text (local)         │   │
│  │  • Face → Emotion (local)       │   │
│  │  • Video never leaves device    │   │
│  └─────────────────────────────────┘   │
│                  │                      │
│                  ▼                      │
│  ┌─────────────────────────────────┐   │
│  │  Only Structured Data Exported  │   │
│  │  • Glucose readings             │   │
│  │  • Compliance timestamps        │   │
│  │  • Anonymized behavior scores   │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

---

## Project Structure

```
play-protect/
├── docs/
│   ├── architecture/
│   │   ├── system-design.md
│   │   ├── privacy-model.md
│   │   └── agent-orchestration.md
│   ├── user-journeys/
│   │   ├── type1-diabetes-journey.md
│   │   └── asthma-management-journey.md
│   └── personas/
│       └── child-life-specialist.md
├── src/
│   ├── play_protect/
│   │   ├── __init__.py
│   │   ├── companion/
│   │   │   ├── __init__.py
│   │   │   ├── agent.py
│   │   │   ├── translator.py
│   │   │   └── characters/
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── supervisor.py
│   │   │   ├── companion_agent.py
│   │   │   ├── medical_alerter.py
│   │   │   └── graph.py
│   │   ├── edge/
│   │   │   ├── __init__.py
│   │   │   ├── vision.py
│   │   │   ├── voice.py
│   │   │   └── vitals.py
│   │   ├── medical/
│   │   │   ├── __init__.py
│   │   │   ├── conditions.py
│   │   │   ├── thresholds.py
│   │   │   └── sbar.py
│   │   └── stories/
│   │       ├── __init__.py
│   │       ├── narratives.py
│   │       └── quests.py
│   └── tests/
├── config/
│   ├── characters/
│   │   ├── dragon.yaml
│   │   └── forest-spirit.yaml
│   └── conditions/
│       ├── type1-diabetes.yaml
│       └── asthma.yaml
├── requirements.txt
└── pyproject.toml
```

---

## Quick Start

```bash
# Clone the repository
git clone https://github.com/your-org/play-protect.git
cd play-protect

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the demo companion
python -m play_protect.demo
```

---

## Why This Wins Track 3: Human-Centered Care

Most healthcare apps focus on the **doctor's efficiency**. Play-Protect focuses on the **patient's quality of life.**

It solves the "Adherence" problem—getting kids to follow a care plan—not through force, but through **empathy and imagination.**

### Key Differentiators

1. **Medical Trauma Prevention**: Reframes chronic illness management as heroic adventure
2. **Privacy by Design**: Edge-first architecture ensures child data never leaves the home
3. **Agentic Intelligence**: Proactively manages situations, doesn't just passively alert
4. **Multi-Modal Understanding**: Combines voice, vision, and vitals for holistic assessment

---

## Documentation

- [System Architecture](docs/architecture/system-design.md)
- [Privacy Model](docs/architecture/privacy-model.md)
- [Agent Orchestration](docs/architecture/agent-orchestration.md)
- [Type 1 Diabetes User Journey](docs/user-journeys/type1-diabetes-journey.md)
- [Child Life Specialist Persona](docs/personas/child-life-specialist.md)

---

## License

Apache 2.0 - See [LICENSE](LICENSE) for details.

---

## Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

---

*"Every child deserves to be the hero of their own story—especially when facing a dragon of their own."*
