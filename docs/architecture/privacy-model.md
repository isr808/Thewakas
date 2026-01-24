# Play-Protect Privacy Model

## Privacy-First Philosophy

> "In 2026, privacy is non-negotiable."

Play-Protect is designed with the fundamental principle that **no sensitive audio, video, or imagery of children should ever leave the home**. This document outlines our comprehensive privacy architecture.

---

## Core Privacy Principles

### 1. Edge-First Processing

All biometric and behavioral analysis happens on the local device:

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRIVACY BOUNDARY                              │
│                    (Never Crosses)                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   INSIDE THE HOME (Edge Device)                                  │
│   ════════════════════════════════                               │
│                                                                  │
│   ┌─────────────────────────────────────────────────────────┐   │
│   │  RAW DATA (Never Stored, Never Transmitted)             │   │
│   │                                                          │   │
│   │  • Video frames from camera                              │   │
│   │  • Audio waveforms from microphone                       │   │
│   │  • Voice recordings                                      │   │
│   │  • Facial images                                         │   │
│   │                                                          │   │
│   │  Lifecycle: Processed in RAM → Immediately discarded    │   │
│   └─────────────────────────────────────────────────────────┘   │
│                            │                                     │
│                            ▼                                     │
│   ┌─────────────────────────────────────────────────────────┐   │
│   │  DERIVED DATA (Stored Locally, Encrypted)               │   │
│   │                                                          │   │
│   │  • Emotion labels (happy, tired, anxious)                │   │
│   │  • Engagement scores (1-10)                              │   │
│   │  • Activity levels (active, resting, sleeping)          │   │
│   │  • Conversation intents (no raw text stored)            │   │
│   │                                                          │   │
│   │  Storage: AES-256 encrypted, device-locked keychain     │   │
│   └─────────────────────────────────────────────────────────┘   │
│                                                                  │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                               ▼ (Encrypted, E2E)
┌─────────────────────────────────────────────────────────────────┐
│   TRANSMITTED DATA (Structured, Non-Identifying)                │
│                                                                  │
│   • Glucose readings with timestamps                             │
│   • Medication compliance confirmations                          │
│   • Anonymized risk scores                                       │
│   • SBAR reports (structured clinical format)                    │
│                                                                  │
│   Encryption: TLS 1.3 + E2E encryption to specific recipients   │
└─────────────────────────────────────────────────────────────────┘
```

### 2. Data Minimization

We only collect what is absolutely necessary:

| Data Type | Collected? | Justification |
|-----------|------------|---------------|
| Child's face (image) | ❌ NO | Expression labels derived, image discarded |
| Child's voice (audio) | ❌ NO | Text + tone labels derived, audio discarded |
| Child's name | ✅ YES | Required for personalization |
| Medical readings | ✅ YES | Core functionality for care management |
| Location | ❌ NO | Not needed for functionality |
| Browsing history | ❌ NO | Not applicable |
| Third-party app data | ❌ NO | Not collected |

### 3. Purpose Limitation

Data is only used for its stated purpose:

```
Glucose Reading
├── Used for: Risk assessment, trend analysis, care plan compliance
├── Shared with: Parent app, healthcare provider portal
├── NOT used for: Advertising, profiling, third-party analytics
└── Retention: 90 days locally, per healthcare provider retention policy
```

---

## Technical Privacy Controls

### On-Device ML Models

All machine learning inference runs locally using optimized models:

| Model | Size | Framework | Purpose |
|-------|------|-----------|---------|
| Whisper Tiny | 39MB | ONNX | Speech-to-text |
| MediaPipe Face Mesh | 2MB | TFLite | Expression detection |
| Emotion Classifier | 15MB | CoreML/TFLite | Voice emotion |
| Llama-3 8B (Q4) | 4.5GB | llama.cpp | Conversation |

### Memory-Only Processing

```python
class PrivacyAwareProcessor:
    """
    All raw data processing happens in memory.
    No raw data is ever written to disk.
    """
    
    def process_frame(self, frame: np.ndarray) -> EmotionLabel:
        # Process in memory
        face_mesh = self.mediapipe.process(frame)
        emotion = self.emotion_classifier(face_mesh)
        
        # Frame is NEVER stored
        # Only the emotion label is retained
        del frame
        
        return emotion  # Just a string: "happy", "tired", etc.
    
    def process_audio(self, audio: np.ndarray) -> TranscriptWithTone:
        # Transcribe in memory
        text = self.whisper.transcribe(audio)
        tone = self.tone_classifier(audio)
        
        # Audio is NEVER stored
        del audio
        
        # Text is used for session only, not persisted
        return TranscriptWithTone(text=text, tone=tone)
```

### Encryption at Rest

```yaml
# Local Storage Encryption Configuration
encryption:
  algorithm: AES-256-GCM
  key_derivation: PBKDF2-SHA256 (100,000 iterations)
  key_storage: 
    ios: Secure Enclave
    android: Android Keystore (StrongBox when available)
    linux: TPM 2.0 or software fallback
  
  encrypted_data:
    - medical_readings.db
    - compliance_log.db
    - story_progress.db
    - user_preferences.db
  
  unencrypted_data:
    - app_assets/  # Images, sounds - no PII
    - model_weights/  # ML models - no PII
```

### Network Security

```
┌─────────────────────────────────────────────────────────────────┐
│                    NETWORK ARCHITECTURE                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Device                          Cloud Services                  │
│  ══════                          ══════════════                  │
│                                                                  │
│  ┌──────────┐    TLS 1.3 +      ┌──────────────────────────┐   │
│  │          │    E2E Encryption  │                          │   │
│  │  Play-   │───────────────────►│  Parent App Backend     │   │
│  │  Protect │    Certificate     │  (Minimal data relay)    │   │
│  │          │    Pinning         │                          │   │
│  └──────────┘                    └──────────────────────────┘   │
│       │                                                          │
│       │         FHIR R4 +        ┌──────────────────────────┐   │
│       │         mTLS             │                          │   │
│       └─────────────────────────►│  Healthcare Provider    │   │
│                                  │  Portal (HIPAA)         │   │
│                                  │                          │   │
│                                  └──────────────────────────┘   │
│                                                                  │
│  ⛔ NO connections to:                                          │
│     • Advertising networks                                       │
│     • Analytics platforms                                        │
│     • Social media                                               │
│     • Third-party data brokers                                   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Parental Controls

### Transparency Dashboard

Parents have full visibility into system behavior:

```
┌─────────────────────────────────────────────────────────────────┐
│  PARENT DASHBOARD - Privacy & Data                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  📊 Data Collected Today                                        │
│  ────────────────────────                                        │
│  • Glucose readings: 24 (every 5 min from CGM)                  │
│  • Medication confirmations: 3                                   │
│  • Emotion snapshots: 47 (labels only, no images)               │
│  • Conversation turns: 89 (not stored, session only)            │
│                                                                  │
│  🔒 Privacy Status                                              │
│  ────────────────────                                            │
│  ✅ All video processed on-device (0 frames transmitted)        │
│  ✅ All audio processed on-device (0 seconds transmitted)       │
│  ✅ Local encryption: Active                                    │
│  ✅ Healthcare sync: Connected (last sync 5 min ago)            │
│                                                                  │
│  ⚙️ Controls                                                    │
│  ────────────────                                                │
│  [ ] Enable camera for expression detection          [ON]       │
│  [ ] Enable microphone for voice interaction         [ON]       │
│  [ ] Share data with healthcare provider             [ON]       │
│  [ ] Anonymous usage analytics (helps improve app)   [OFF]      │
│                                                                  │
│  [Download My Child's Data]  [Delete All Data]                  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Granular Permissions

Parents can disable specific features:

| Feature | Default | Impact if Disabled |
|---------|---------|-------------------|
| Camera | ON | No expression-based personalization |
| Microphone | ON | Text-only interaction required |
| CGM Sync | ON | Manual glucose entry needed |
| Healthcare Sharing | ON | Provider doesn't see real-time data |
| Story Cloud Sync | OFF | Story progress local only |

---

## COPPA & GDPR-K Compliance

### COPPA (Children's Online Privacy Protection Act)

| Requirement | Play-Protect Implementation |
|-------------|----------------------------|
| Verifiable parental consent | Required before first use; OAuth-based parent verification |
| Clear privacy notice | In-app + website, child-appropriate version available |
| Data minimization | Only collect what's necessary (see above) |
| Parental access | Full data export available in dashboard |
| Parental deletion | One-click full deletion with confirmation |
| Reasonable security | AES-256, TLS 1.3, secure key storage |
| No behavioral advertising | No advertising of any kind |

### GDPR Article 8 (Child Consent)

| Requirement | Play-Protect Implementation |
|-------------|----------------------------|
| Holder of parental responsibility consent | Required for users under 16 |
| Age-appropriate privacy information | Companion explains privacy in story terms |
| Right to erasure | Full deletion available |
| Data portability | JSON export of all data |
| DPO contact | Available in settings |

---

## Threat Model

### Threats Mitigated

| Threat | Mitigation |
|--------|-----------|
| Cloud data breach | No sensitive data in cloud |
| Man-in-the-middle | Certificate pinning, E2E encryption |
| Device theft | Full-disk encryption, secure enclave keys |
| Insider threat | No employee access to child data |
| Subpoena/legal | Minimal data to hand over; no raw media |
| Advertising surveillance | No ad SDKs, no analytics trackers |

### Residual Risks

| Risk | Likelihood | Mitigation |
|------|-----------|-----------|
| Sophisticated local device attack | Low | Regular security updates |
| Parent account compromise | Medium | 2FA required, session limits |
| Healthcare portal breach | Low (external) | Data is structured, not raw media |

---

## Audit & Compliance

### Annual Third-Party Audit

Play-Protect undergoes annual security and privacy audits by:
- SOC 2 Type II certified auditor
- Pediatric privacy specialist review
- HIPAA compliance verification

### Continuous Monitoring

```yaml
monitoring:
  privacy_metrics:
    - name: raw_data_storage_events
      threshold: 0  # Should NEVER happen
      alert: immediate
    
    - name: unencrypted_network_calls
      threshold: 0
      alert: immediate
    
    - name: third_party_sdk_calls
      threshold: 0
      alert: immediate
  
  automated_testing:
    - network_traffic_analysis: daily
    - storage_scan_for_media: daily
    - encryption_verification: weekly
```

---

## Child-Friendly Privacy Explanation

The companion can explain privacy to children in age-appropriate terms:

> **Child:** "Do you tell other people what I say?"
>
> **Dragon Companion:** "Great question, hero! What we talk about stays right here with us, like a secret adventure diary. I only tell your grown-ups if you need help, like if your energy crystals are running low. Your pictures and voice stay in our secret hideout and never fly away anywhere else. You're safe with me!"

---

## Contact

Privacy Officer: privacy@play-protect.health

Data Protection Inquiries: dpo@play-protect.health
