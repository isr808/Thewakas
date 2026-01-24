# Play-Protect System Design

## Overview

Play-Protect is a multi-agent agentic AI system designed to transform pediatric chronic care management into an engaging, child-friendly experience. The system operates across three layers: Interface, Edge Processing, and Agent Orchestration.

---

## System Layers

### Layer 1: Interface Layer (Child Touchpoints)

The child interacts with Play-Protect through one of several modalities:

```
┌─────────────────────────────────────────────────────────────────┐
│                    INTERFACE OPTIONS                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐ │
│  │ SMART PLUSH │  │ AR OVERLAY  │  │    TABLET COMPANION     │ │
│  │             │  │             │  │                         │ │
│  │ • Physical  │  │ • Camera    │  │ • Full-screen pet       │ │
│  │   cuddle    │  │   overlay   │  │ • Touch interaction     │ │
│  │ • Voice I/O │  │ • Spatial   │  │ • Visual storytelling   │ │
│  │ • Haptic    │  │   awareness │  │ • Game mechanics        │ │
│  │   feedback  │  │ • Gesture   │  │                         │ │
│  │             │  │   control   │  │                         │ │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘ │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

#### Smart Plush Implementation
- Embedded microphone array for voice capture
- Speaker for companion voice output
- BLE connectivity to edge hub
- Haptic motors for "heartbeat" feedback
- LED eyes for emotional expression

#### AR Character Implementation
- ARKit/ARCore-based character rendering
- Real-world anchor points (child's room)
- Gesture recognition for interaction
- Spatial audio for immersive experience

#### Tablet Companion Implementation
- Full-featured 2D/3D animated character
- Touch-based interaction
- Rich visual storytelling canvas
- Gamification elements (badges, quests, progress)

---

### Layer 2: Edge Processing Layer

All sensitive data processing happens on-device. This is non-negotiable for child privacy.

```
┌─────────────────────────────────────────────────────────────────┐
│                    EDGE PROCESSING HUB                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    INPUT PROCESSORS                       │  │
│  │                                                           │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────────────┐  │  │
│  │  │   VOICE    │  │   VISION   │  │     VITALS         │  │  │
│  │  │            │  │            │  │                    │  │  │
│  │  │ • Whisper  │  │ • MediaPipe│  │ • CGM Integration  │  │  │
│  │  │   (tiny)   │  │ • Face     │  │ • Heart Rate       │  │  │
│  │  │ • Emotion  │  │   Mesh     │  │ • SpO2             │  │  │
│  │  │   from     │  │ • Pose     │  │ • Activity         │  │  │
│  │  │   voice    │  │   Detection│  │                    │  │  │
│  │  └─────┬──────┘  └─────┬──────┘  └────────┬───────────┘  │  │
│  │        │               │                  │               │  │
│  │        └───────────────┼──────────────────┘               │  │
│  │                        ▼                                  │  │
│  │  ┌──────────────────────────────────────────────────────┐│  │
│  │  │              MICRO-AURA DETECTOR                     ││  │
│  │  │                                                      ││  │
│  │  │  Fuses multimodal signals to detect early warning   ││  │
│  │  │  signs of medical events:                           ││  │
│  │  │  • Hypoglycemia (lethargy + pale face + low BG)     ││  │
│  │  │  • Asthma flare (posture + breathing + activity)    ││  │
│  │  │  • Mood crash (voice tone + facial + activity)      ││  │
│  │  └──────────────────────────────────────────────────────┘│  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    LOCAL LLM ENGINE                       │  │
│  │                                                           │  │
│  │  Model: Llama-3 8B / Mistral 7B (4-bit quantized)        │  │
│  │  Runtime: llama.cpp / MLX (Apple) / ONNX Runtime         │  │
│  │  Context: Child Life Specialist + Character Persona      │  │
│  │                                                           │  │
│  │  Capabilities:                                            │  │
│  │  • Natural language understanding                         │  │
│  │  • Medical-to-narrative translation                       │  │
│  │  • Symptom assessment from conversation                   │  │
│  │  • Story generation and quest creation                    │  │
│  │                                                           │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

#### Voice Processing Pipeline
```
Audio → VAD → Whisper (tiny) → Text → Emotion Classifier → Intent Parser
                                              │
                                              ▼
                                    [emotion: happy/sad/tired/anxious]
                                    [intent: question/statement/request]
```

#### Vision Processing Pipeline
```
Camera → Face Detection → MediaPipe Face Mesh → Expression Analysis
                                    │
                                    ▼
                        [expression: smile/frown/neutral/distressed]
                        [engagement: high/medium/low/distracted]
```

#### Vitals Integration Pipeline
```
CGM BLE → Glucose Reading → Trend Analysis → Risk Score
         ├─ Current Value
         ├─ Rate of Change
         └─ Time in Range
```

---

### Layer 3: Multi-Agent Orchestration

The system uses a LangGraph-based multi-agent architecture to handle the complexity of balancing playful interaction with medical seriousness.

```
┌─────────────────────────────────────────────────────────────────┐
│                  AGENT ORCHESTRATION (LangGraph)                │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│                    ┌──────────────────┐                         │
│                    │    SUPERVISOR    │                         │
│                    │      AGENT       │                         │
│                    │                  │                         │
│                    │  Decides which   │                         │
│                    │  agent handles   │                         │
│                    │  current state   │                         │
│                    └────────┬─────────┘                         │
│                             │                                   │
│           ┌─────────────────┼─────────────────┐                 │
│           ▼                 ▼                 ▼                 │
│  ┌─────────────────┐ ┌────────────┐ ┌──────────────────┐       │
│  │   COMPANION     │ │   STORY    │ │  MEDICAL ALERTER │       │
│  │     AGENT       │ │   AGENT    │ │      AGENT       │       │
│  │                 │ │            │ │                  │       │
│  │ • Playful chat  │ │ • Quest    │ │ • SBAR reports   │       │
│  │ • Games         │ │   creation │ │ • Parent alerts  │       │
│  │ • Comfort       │ │ • Progress │ │ • HCP portal     │       │
│  │ • Distraction   │ │   tracking │ │ • Emergency      │       │
│  └─────────────────┘ └────────────┘ └──────────────────┘       │
│                                                                 │
│  State Graph:                                                   │
│  ┌──────┐    ┌──────────┐    ┌─────────┐    ┌────────────┐     │
│  │ IDLE │───►│ ENGAGING │───►│ PLAYING │───►│ MONITORING │     │
│  └──────┘    └──────────┘    └─────────┘    └──────┬─────┘     │
│       ▲                                            │            │
│       │                        ┌───────────────────┘            │
│       │                        ▼                                │
│       │               ┌────────────────┐                        │
│       │               │    ALERTING    │                        │
│       │               │                │                        │
│       │               │ • Calm-down    │                        │
│       │               │   game active  │                        │
│       │               │ • Parent       │                        │
│       │               │   notified     │                        │
│       └───────────────┴────────────────┘                        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Architecture

### Normal Operation Flow

```
1. Child speaks: "I feel weird"
                    │
                    ▼
2. Voice Processor: text="I feel weird", emotion=uncertain, tone=flat
                    │
                    ▼
3. Vision Processor: expression=neutral, color=slightly_pale, posture=slouched
                    │
                    ▼
4. Vitals: glucose=72mg/dL, trend=falling, heart_rate=88
                    │
                    ▼
5. Micro-Aura Detector: risk_score=0.73 (HIGH - possible hypoglycemia)
                    │
                    ▼
6. Supervisor Agent: route → MEDICAL_ALERTER (risk > 0.7)
                    │
                    ▼
7. Medical Alerter:
   ├─► Companion says: "Hey buddy, I think we need a snack quest!
   │                    My energy crystals are running low too.
   │                    Let's go find something yummy together!"
   │
   ├─► Parent App: "⚠️ Low glucose detected (72 mg/dL, falling).
   │               [Child] reported feeling 'weird'. Companion is
   │               guiding toward snack. Recommend supervision."
   │
   └─► Healthcare Portal: SBAR Report logged
```

### Compliance Tracking Flow

```
1. Care Plan: Medication due at 2:00 PM
                    │
                    ▼
2. Companion Agent activates "Quest Mode":
   "Hero! The Magic Shield needs recharging. Ready for your power-up?"
                    │
                    ▼
3. Vision Processor monitors (privacy-safe):
   - Detects medication container in frame
   - Observes taking motion
   - Confirms completion gesture
                    │
                    ▼
4. Compliance recorded (timestamp only, no images stored)
                    │
                    ▼
5. Story Agent unlocks new chapter:
   "Amazing! Your shield is GLOWING! A new path has opened in the forest..."
                    │
                    ▼
6. Parent App: "✓ 2:00 PM medication taken"
```

---

## Hardware Requirements

### Minimum Edge Device Specs

| Component | Requirement | Recommendation |
|-----------|-------------|----------------|
| **CPU** | ARM Cortex-A76 or equivalent | Apple M1/M2, Snapdragon 8 Gen 2 |
| **RAM** | 8GB minimum | 16GB for smooth operation |
| **Storage** | 32GB free | 64GB for full story library |
| **NPU/GPU** | Required for local LLM | Apple Neural Engine, Qualcomm Hexagon |
| **Camera** | 720p minimum | 1080p with low-light capability |
| **Microphone** | Single mic minimum | Array mic for better voice pickup |

### Tested Platforms

- **iPad Pro (M2)**: Full performance, recommended
- **Samsung Galaxy Tab S9**: Full performance
- **Raspberry Pi 5 + Coral TPU**: Edge hub configuration
- **NVIDIA Jetson Orin Nano**: Development/research platform

---

## Security Considerations

### Data Classification

| Data Type | Classification | Storage | Transmission |
|-----------|---------------|---------|--------------|
| Raw video/audio | NEVER STORED | In-memory only | Never |
| Facial expressions | Session only | RAM | Never |
| Glucose readings | Persistent | Encrypted local | Parent app (E2E) |
| Compliance records | Persistent | Encrypted local | HCP portal (E2E) |
| Conversation text | Session only | RAM | Never |
| Story progress | Persistent | Local | Optional cloud sync |

### Threat Model

See [Privacy Model](privacy-model.md) for complete threat analysis.

---

## Integration Points

### CGM Integration
- Dexcom G7 (Bluetooth LE)
- Libre 3 (via LibreLink)
- Medtronic Guardian (via CareLink)

### EHR Integration
- FHIR R4 API for pediatric records
- SBAR report format for clinical handoffs
- HL7v2 for legacy systems

### Smart Home Integration
- Matter/Thread for future smart toy connectivity
- HomeKit/Google Home for ambient awareness

---

## Performance Targets

| Metric | Target | Measurement |
|--------|--------|-------------|
| Voice response latency | < 500ms | Time from speech end to companion start |
| Risk detection latency | < 2s | Time from sensor input to alert decision |
| LLM inference | < 3s | Time to generate response |
| Battery impact | < 15% | Additional drain vs. baseline tablet use |
| Memory footprint | < 4GB | Peak RAM usage during operation |

---

## Next Steps

1. [Privacy Model Documentation](privacy-model.md)
2. [Agent Orchestration Details](agent-orchestration.md)
3. [User Journey: Type 1 Diabetes](../user-journeys/type1-diabetes-journey.md)
