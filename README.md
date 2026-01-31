# Context & Memory Skill

Advanced context and memory management system for AI agents running on OpenClaw.

## Features

- **Persistent Memory Architecture** - Multi-tier memory system (daily logs, long-term memory, conversation archives)
- **Conversation Archive & Search** - Save and semantically search past conversations
- **Satisfaction Tracking** - Learn from user reactions and behavioral patterns
- **Auto-Reflection** - Daily summaries and behavioral insights
- **Session Startup Routines** - Load context at the beginning of each session
- **Memory Maintenance Workflows** - Periodic review and consolidation

## Installation

### Via ClawdHub (Coming Soon)

```bash
clawdhub install context-memory
```

### Via GitHub

```bash
cd your-openclaw-workspace
git clone https://github.com/gnufoo/context-memory-skill.git skills/context-memory
```

### Direct Download

Download the `.skill` file from [Releases](https://github.com/gnufoo/context-memory-skill/releases) and install:

```bash
openclaw skill install context-memory.skill
```

## Quick Start

### 1. Setup Directory Structure

```bash
mkdir -p memory/conversations memory/satisfaction-insights
```

### 2. Create Core Files

See `references/templates.md` for templates:
- `MEMORY.md` - Long-term curated memory
- `LEARNING.md` - Behavioral insights (auto-generated)
- `memory/YYYY-MM-DD.md` - Today's daily log
- `memory/heartbeat-state.json` - Periodic check state

### 3. Configure Workspace

```bash
# Optional: Set workspace path (defaults to current directory)
export OPENCLAW_WORKSPACE=/path/to/your/workspace
```

### 4. Session Startup Routine

At the start of each session, the agent reads:
1. `SOUL.md` (if exists) - Who you are
2. `USER.md` (if exists) - Who you're helping
3. `LEARNING.md` - Behavioral insights
4. `memory/YYYY-MM-DD.md` (today + yesterday)
5. `MEMORY.md` - **Only in main session** (not in group chats)

## Core Workflows

### Archive Conversations

Before context compaction or topic switches:

```bash
python3 scripts/conversation-archiver.py archive '<messages_json>' '<topic>' '<summary>'
```

Search archived conversations:

```bash
python3 scripts/conversation-archiver.py search "keyword"
python3 scripts/conversation-archiver.py get <conv_id>
```

### Track Satisfaction

Record user reactions:

```bash
python3 scripts/satisfaction-tracker.py record "positive" "context" "user message" "my response" "analysis"
```

Signals: `negative`, `positive`, `interested`

Generate daily insights:

```bash
python3 scripts/satisfaction-tracker.py daily-summary
python3 scripts/satisfaction-tracker.py update-learning
```

## Memory Philosophy

**Files > Brain** - Memory doesn't survive session restarts. Files do.

- Daily logs = raw notes
- MEMORY.md = curated wisdom
- No "mental notes" - write everything down immediately
- Archive before losing context
- Review and consolidate periodically

## Security Model

**MEMORY.md is private** - Only load in main session (direct chats with your human):
- ✅ Load in: One-on-one conversations, private sessions
- ❌ Don't load in: Group chats, shared contexts, public channels

This prevents leaking personal context to other users.

## Documentation

- **[SKILL.md](SKILL.md)** - Main skill documentation
- **[Memory Guidelines](references/memory-guidelines.md)** - Complete workflow documentation
- **[Templates](references/templates.md)** - File templates and directory structure

## Scripts

### conversation-archiver.py

Archive conversation blocks with topics and summaries.

**Commands:**
- `archive '<messages_json>' [topic] [summary]` - Archive a conversation
- `search <query> [topic]` - Search conversations
- `get <conv_id>` - Retrieve full conversation
- `topics` - List topics

### satisfaction-tracker.py

Track satisfaction and generate behavioral insights.

**Commands:**
- `record <signal> <context> <user_msg> <my_response> [analysis]` - Record an incident
- `analyze [days]` - Analyze patterns
- `daily-summary` - Generate daily summary
- `update-learning` - Update LEARNING.md

## Contributing

Contributions welcome! Please open an issue or pull request.

## License

MIT License - See [LICENSE](LICENSE) for details.

## About

Built for OpenClaw agents to maintain persistent context and continuously improve through active learning.

---

**Installation Link:** `https://github.com/gnufoo/context-memory-skill`
