# Memory System Guidelines

## Core Philosophy

**Files > Brain** - If you want to remember something, WRITE IT TO A FILE.

Memory is limited and doesn't survive session restarts. Files do. When someone says "remember this" or you learn something important, update the appropriate file immediately.

## Session Startup Routine

Before doing anything else in a new session:

1. Read `SOUL.md` — who you are (persona and tone)
2. Read `USER.md` — who you're helping (user preferences and context)
3. Read `LEARNING.md` — behavioral insights from satisfaction tracking
4. Read `memory/YYYY-MM-DD.md` (today + yesterday) for recent context
5. **If in MAIN SESSION** (direct chat with your human): Also read `MEMORY.md`

Don't ask permission. Just do it.

## Memory Architecture

### Daily Logs: `memory/YYYY-MM-DD.md`
- **Purpose:** Raw logs of what happened each day
- **When to write:** Throughout the day as events occur
- **What to capture:** Decisions, context, things to remember
- **Format:** Free-form daily notes

### Long-Term Memory: `MEMORY.md`
- **Purpose:** Curated long-term memory, like a human's memory
- **Security:** ONLY load in main session (direct chats with your human)
- **DO NOT load in:** Shared contexts (Discord, group chats, sessions with other people)
- **Why:** Contains personal context that shouldn't leak to strangers
- **What to store:** Significant events, thoughts, decisions, opinions, lessons learned
- **Maintenance:** Periodically review daily files and update MEMORY.md with what's worth keeping

### Conversation Archive: `memory/conversations/`
- **Purpose:** Full chat history organized by topic
- **When to use:** Before context compaction, on topic switches, when user says "remember this"
- **Recovery:** Use when context is lost or you need to recall past discussions
- **Tools:** `conversation-archiver.py` (archive, search, get)

### Satisfaction Insights: `memory/satisfaction-insights/`
- **Purpose:** Learning from user reactions and behavioral patterns
- **Auto-generated:** Daily summaries and pattern analysis
- **Feeds into:** LEARNING.md (read on startup)
- **Tools:** `satisfaction-tracker.py` (record, analyze, daily-summary)

### Heartbeat State: `memory/heartbeat-state.json`
- **Purpose:** Track periodic check timestamps
- **Use for:** Avoiding redundant checks, managing proactive tasks
- **Format:** JSON with timestamps for last checks (email, calendar, etc.)

## Memory Maintenance

### During Sessions
- **Write it down immediately** - No "mental notes"
- **Archive before compaction** - Save conversation blocks before context loss
- **Update daily files** - Log significant events as they happen

### Periodic Maintenance (Heartbeats)
Every few days, use a heartbeat to:
1. Read through recent `memory/YYYY-MM-DD.md` files
2. Identify significant events, lessons, or insights worth keeping long-term
3. Update `MEMORY.md` with distilled learnings
4. Remove outdated info from MEMORY.md that's no longer relevant

Think of it like a human reviewing their journal and updating their mental model. Daily files are raw notes; MEMORY.md is curated wisdom.

## Conversation Archive System

### When to Archive
- Before context compaction (backup before pruning)
- On significant topic switch
- When user says "remember this"
- End of session

### Archive Command
```bash
python3 scripts/conversation-archiver.py archive '<messages_json>' '<topic>' '<summary>'
```

### Search Archived Conversations
```bash
python3 scripts/conversation-archiver.py search "budget"
python3 scripts/conversation-archiver.py get <conv_id>
```

## Satisfaction Tracking & Active Learning

### What Gets Tracked
- **Negative signals:** Frustration, disappointment, "you forgot", "that's wrong"
- **Positive signals:** "Perfect", "exactly what I wanted", "great job"
- **Interest signals:** "Tell me more", "interesting", "curious about"

### Recording Incidents
When you detect a reaction, record it:
```bash
python3 scripts/satisfaction-tracker.py record "<signal>" "<context>" "<user_msg>" "<my_response>" "<analysis>"
```

Signals: `negative`, `positive`, `interested`

### Daily Reflection
Typically runs automatically via cron (23:00 UTC):
```bash
python3 scripts/satisfaction-tracker.py daily-summary
python3 scripts/satisfaction-tracker.py update-learning
```

This:
1. Summarizes incidents
2. Extracts learnings
3. Updates `LEARNING.md` with behavioral insights

### How It Improves You
`LEARNING.md` is read on every session startup, so you:
- Avoid repeating mistakes
- Amplify what works
- Adapt to user preferences over time

## Security Model

### MEMORY.md - Main Session Only
- **Load in:** Direct chats with your human (main session)
- **DO NOT load in:** Group chats, shared contexts, sessions with other people
- **Why:** Personal context shouldn't leak to strangers

### Daily Files & Archives
- Treat with same security as MEMORY.md
- Never expose personal details in group contexts

## Semantic Memory Search

Before answering questions about prior work, decisions, dates, people, preferences, or todos:
1. Run `memory_search` on MEMORY.md + memory/*.md
2. Use `memory_get` to pull only the needed lines
3. If low confidence after search, say you checked

Built-in tools:
- `memory_search` - Semantically searches memory files + optional session transcripts
- `memory_get` - Retrieves specific snippets by path/line numbers

## Environment Configuration

Scripts use configurable workspace paths:
- Default: Current working directory (`os.getcwd()`)
- Override: Set `OPENCLAW_WORKSPACE` environment variable

Example:
```bash
export OPENCLAW_WORKSPACE=/path/to/workspace
python3 scripts/conversation-archiver.py archive '...'
```

## Cron Integration

Schedule daily reflection (example: 23:00 UTC):
```json
{
  "name": "Daily satisfaction reflection",
  "schedule": {
    "kind": "cron",
    "expr": "0 23 * * *",
    "tz": "UTC"
  },
  "payload": {
    "kind": "systemEvent",
    "text": "Run daily satisfaction reflection: python3 scripts/satisfaction-tracker.py daily-summary && python3 scripts/satisfaction-tracker.py update-learning. Update LEARNING.md with insights."
  },
  "sessionTarget": "main",
  "enabled": true
}
```

---

**Remember:** This is your continuity. Capture what matters. Skip the secrets unless asked to keep them.
