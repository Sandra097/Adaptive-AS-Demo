# Dummy Autosuggest User Logs Dataset – Generation Instructions

This document describes how to generate a dummy dataset for autosuggest user interaction logs in **CSV format**.

---

## 1. Output Format

- File format: **`.csv`**
- Include a header row
- Output should contain only fictional data (no real users)

---

## 2. Required Columns

Use the following column names **exactly as written**:

| Column Name | Description |
|------------|-------------|
| UserId | Unique identifier for the user |
| PreviousQuery | The previous full query typed by the user before the current session |
| Prefix | The current prefix typed by the user |
| Market | The user’s market (use values from the attached reference file) |
| UiLanguage | The user’s UI language (use values from the attached reference file) |
| Region | The user’s region (use values from the attached reference file) |
| Time | Timestamp of the event in `hh:mm:ss` format |
| CVID | Conversation ID representing one search session |
| EventId | Event ID representing one typing step (one prefix) |
| Position | Position of the suggestion in the list (1–4) |
| Suggestion | The suggestion text shown to the user |
| SuggestionClick | Boolean indicating whether this suggestion was clicked (`true` / `false`) |

---

## 3. Dataset Size & Scope

- Generate data for **5 unique users**
- Each user must have multiple conversations (CVIDs)
- Conversations should span multiple days (can be simulated)

### Click‑through distribution requirements

To ensure realistic and distinct user behavior:

- **User 1:** No CVIDs with any suggestion clicks (0% CTR user)
- **User 2:** 1–2 CVIDs with a click (low CTR user)
- **User 3:** Moderate number of CVIDs with clicks (medium CTR user)
- **User 4:** High number of CVIDs with clicks (high CTR user)
- **User 5:** Very high number of CVIDs with clicks (power user)

CTR (click‑through rate) should be clearly different for each user.

---

## 4. Data Structure Rules

### 4.1 User Level

- Exactly **5 unique `UserId` values**
- Each user must have **multiple CVIDs**

### 4.2 Conversation Level (CVID)

- Each CVID represents one search session
- Each CVID must contain **multiple EventIds**

### 4.3 Event Level (EventId)

- Each EventId represents **one prefix typed by the user**
- Time must increase sequentially within the same CVID
- **Typing speed must vary by user and correlate with CTR behavior**:
  - Low CTR users (e.g., User 1 & User 2) should generally have **high typing speed** (shorter time gaps)
  - Medium CTR users should have moderate typing speed
  - High CTR users (User 4 & User 5) should generally have slower typing speed
  - Simulate this using different delays between prefixes in the `Time` field
  - Example ranges:
    - Fast typers: 100–300 ms between prefixes
    - Average typers: 400–800 ms between prefixes
    - Slow typers: 1–3 seconds between prefixes
  - A single user may still vary speed slightly across CVIDs, but their overall pattern should reflect their CTR group

- **Typing speed must vary by user and by session**:
  - Simulate different delays between prefixes using the `Time` field
  - Example patterns:
    - Fast typers: 100–300 ms between prefixes
    - Average typers: 400–800 ms between prefixes
    - Slow typers: 1–3 seconds between prefixes
  - A single user may have different typing speeds across different CVIDs

- Each EventId represents **one prefix typed by the user**
- Time must increase sequentially within the same CVID

### 4.4 Suggestion Rows

For each `(UserId, CVID, EventId)` combination:

- Create **exactly 4 rows**
- One row per suggestion
- `Position` values must be: `1, 2, 3, 4`
- Only **0 or 1 row** per EventId may have `SuggestionClick = true`

**Click behavior rules:**

- If `SuggestionClick = true` for an EventId, the query is considered executed.
- **No further EventIds (prefixes) should exist for that CVID after a click occurs.**
- The clicked suggestion should represent the final executed query for that session.

---

## 5. Example Behavior

### Case A: Suggestion is clicked

If a user types the word **"facebook"** and clicks a suggestion at prefix `face`:

Prefixes typed:

```
f
fa
fac
face   ← suggestion clicked here
```

Rules:

- Same `CVID` for all prefixes
- New `EventId` for each prefix
- Each EventId produces **4 rows**
- One of the 4 rows for prefix `face` has `SuggestionClick = true`
- **No further prefixes or EventIds exist after the click**

---

### Case B: No suggestion is clicked

If a user types the full query **"facebook login page"** without clicking any suggestion:

Prefixes continue until the full query is completed:

```
f → fa → fac → ... → facebook → facebook  → facebook l → ... → facebook login page
```

Rules:

- Same `CVID` for the entire sequence
- No `SuggestionClick = true` for any EventId in this CVID
- Final prefix must equal the full intended query

---

## 6. Data Consistency Requirements

- Prefix must logically align with the suggestion text
- EventId must be unique within a CVID
- CVID must be consistent across all prefixes in the same session
- Time must increase within a CVID
- Market, UiLanguage, and Region must use valid reference values
- All `Prefix` and `Suggestion` values must be in English only (ASCII characters, no other languages or scripts)
- If any EventId in a CVID has `SuggestionClick = true`, it must be the **last EventId for that CVID**
- CVIDs with no clicks must end with a **complete, meaningful full query** (not a partial prefix)

---

## 7. Final Output Checklist

Use this checklist to validate the generated dataset:

- CSV format
- Header row included
- 5 unique users
- Multiple CVIDs per user
- 4 rows per EventId
- Valid timestamps in `hh:mm:ss` format
- Internally consistent UserId, CVID, and EventId relationships
- Prefix and Suggestion fields contain English text only
- Market, UiLanguage, and Region use valid reference values
- CVIDs stop immediately after a suggestion click
- CVIDs without clicks end with a complete full query
- Distinct CTR behavior per user (0%, low, medium, high, very high)
- Varying typing speeds reflected in Time gaps between EventIds
- Fictional data only (no real user data)

---

## 8. Optional Notes

This dataset is intended to simulate **autosuggest telemetry logs** for testing, analytics, and modeling purposes.

---

