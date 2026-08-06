# Thewakas

AI Mining Safety Helmet — startup pitch materials for PitchFund.

## PitchFund deck (rearranged)

Existing coal-mine hazard slides were remapped into the official PitchFund 9-slide structure:

| # | PitchFund section | Source |
|---|-------------------|--------|
| 1 | Title | New title + hazard icons |
| 2 | Problem & Opportunity | Disaster collage + problem narrative |
| 3 | Solution | Existing gas sensing / CMU slide |
| 4 | Business Model & GTM | New |
| 5 | Market & Competition | New |
| 6 | Traction & Validation | Colab PoC metrics |
| 7 | Financial Overview | Illustrative (edit before Q&A) |
| 8 | Funding Ask & Team | Placeholders — set ask / college / names |
| 9 | Vision, Roadmap & Closing | PoC → pilot → fleet roadmap |

**Files**

- `presentation/Thewakas_PitchFund_Deck.pptx`
- `presentation/Thewakas_PitchFund_Deck.pdf`
- `presentation/pitchfund/*.png` (per-slide exports)
- Rebuild: `python3 presentation/build_pitchfund_deck.py`

Edit placeholders at the top of `presentation/build_pitchfund_deck.py` (`TEAM_NAME`, `TEAM_MEMBERS`, `COLLEGE_NAME`, funding ask).
