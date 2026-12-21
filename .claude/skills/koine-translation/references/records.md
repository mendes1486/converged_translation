# Worksheet fields

`worksheet.py` creates these; you fill the empty ones.

| Field | Content |
|---|---|
| `ref`, `greek`, `apparatus`, `absent_from_base_text` | From the source files. Do not edit. |
| `trace[]` | `n`, `surface`, `lemma`, `morph`, `matthew_count` from tagged data; you add `gloss`. Do not edit tags. |
| `literal` | Stiff, close rendering. |
| `rendering` | Natural English. Supplied words in [square brackets]. |
| `supplied[]` | `{"text": "...", "reason": "..."}`, one for each bracketed group, same text. |
| `ambiguities[]` | `{"words": "...", "options": ["...", "..."], "choice": "...", "reason": "..."}` |
| `variants[]` | `{"unit": "...", "note": "..."}` |
| `notes[]` | Idioms (literal wording), wordplay, quotations, tag doubts, key-term decisions, gender choices. |
| `aids[]` | What you actually opened. |
| `self_check` | What you verified and what remains uncertain. |

The trace keeps the formal layer, so the rendering is free to restructure.

Keep your own key-term ledger (lemma, default English, verses that differ, reason). Do not share it
before all drafts are complete.
