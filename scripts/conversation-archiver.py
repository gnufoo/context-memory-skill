#!/usr/bin/env python3
"""
Conversation Archive System
Detects topic switches and archives conversation blocks with summaries
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import hashlib

# Configurable workspace - defaults to current directory
WORKSPACE = Path(os.environ.get("OPENCLAW_WORKSPACE", os.getcwd()))
ARCHIVE_DIR = WORKSPACE / "memory" / "conversations"
INDEX_FILE = ARCHIVE_DIR / "index.json"

# Ensure directories exist
ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)

def load_index() -> Dict[str, Any]:
    """Load or create conversation index"""
    if INDEX_FILE.exists():
        with open(INDEX_FILE) as f:
            return json.load(f)
    return {"conversations": [], "topics": {}}

def save_index(index: Dict[str, Any]):
    """Save conversation index"""
    with open(INDEX_FILE, 'w') as f:
        json.dump(index, f, indent=2)

def generate_conversation_id(messages: List[Dict]) -> str:
    """Generate unique ID for conversation block"""
    content = "".join(m.get("content", "") for m in messages)
    return hashlib.md5(content.encode()).hexdigest()[:12]

def detect_topic_from_messages(messages: List[Dict]) -> str:
    """Extract topic from conversation messages (simple heuristic)"""
    # Look for key phrases in recent messages
    text = " ".join(m.get("content", "")[:200] for m in messages[-5:])
    
    # Common topic indicators
    topics = {
        "budget": ["budget", "proposal", "cost", "expense"],
        "technical": ["implementation", "code", "api", "architecture"],
        "meeting": ["meeting", "sync", "all-hands"],
        "memory": ["memory", "remember", "conversation", "archive"],
        "documentation": ["document", "write", "draft", "doc"]
    }
    
    text_lower = text.lower()
    for topic, keywords in topics.items():
        if any(kw in text_lower for kw in keywords):
            return topic
    
    return "general"

def summarize_conversation(messages: List[Dict]) -> str:
    """Generate brief summary from messages"""
    if not messages:
        return "empty-conversation"
    
    # Take key phrases from user messages
    user_msgs = [m for m in messages if m.get("role") == "user"][:3]
    if user_msgs:
        first_msg = user_msgs[0].get("content", "")[:80]
        # Clean up
        summary = first_msg.replace("\n", " ").strip()
        if len(summary) > 60:
            summary = summary[:57] + "..."
        return summary if summary else "conversation"
    
    return "conversation"

def archive_conversation(
    messages: List[Dict],
    topic: Optional[str] = None,
    summary: Optional[str] = None,
    metadata: Optional[Dict] = None
) -> str:
    """Archive a conversation block"""
    
    if not messages:
        return ""
    
    # Generate metadata
    timestamp = datetime.utcnow()
    conv_id = generate_conversation_id(messages)
    
    if not topic:
        topic = detect_topic_from_messages(messages)
    
    if not summary:
        summary = summarize_conversation(messages)
    
    # Create safe filename
    safe_summary = "".join(c if c.isalnum() or c in ['-', '_'] else '-' 
                          for c in summary.lower())[:50]
    filename = f"{timestamp.strftime('%Y-%m-%d_%H%M')}_{safe_summary}.md"
    filepath = ARCHIVE_DIR / filename
    
    # Build conversation document
    doc_lines = [
        f"# {summary}",
        "",
        f"**Topic:** {topic}",
        f"**Timestamp:** {timestamp.isoformat()}Z",
        f"**Conversation ID:** {conv_id}",
        f"**Message Count:** {len(messages)}",
        ""
    ]
    
    if metadata:
        doc_lines.extend([
            "## Metadata",
            "```json",
            json.dumps(metadata, indent=2),
            "```",
            ""
        ])
    
    doc_lines.extend([
        "## Conversation",
        ""
    ])
    
    # Add messages
    for i, msg in enumerate(messages, 1):
        role = msg.get("role", "unknown")
        content = msg.get("content", "")
        timestamp_str = msg.get("timestamp", "")
        
        doc_lines.append(f"### Message {i} ({role})")
        if timestamp_str:
            doc_lines.append(f"*{timestamp_str}*")
        doc_lines.append("")
        doc_lines.append(content)
        doc_lines.append("")
    
    # Write file
    with open(filepath, 'w') as f:
        f.write("\n".join(doc_lines))
    
    # Update index
    index = load_index()
    
    entry = {
        "id": conv_id,
        "file": filename,
        "topic": topic,
        "summary": summary,
        "timestamp": timestamp.isoformat() + "Z",
        "message_count": len(messages),
        "metadata": metadata or {}
    }
    
    # Add to conversations list
    index["conversations"].append(entry)
    
    # Add to topics index
    if topic not in index["topics"]:
        index["topics"][topic] = []
    index["topics"][topic].append(conv_id)
    
    save_index(index)
    
    return filepath.name

def search_conversations(query: str, topic: Optional[str] = None) -> List[Dict]:
    """Search conversations by query and/or topic"""
    index = load_index()
    results = []
    
    query_lower = query.lower()
    
    for conv in index["conversations"]:
        match = False
        
        # Topic filter
        if topic and conv["topic"] != topic:
            continue
        
        # Text search in summary
        if query_lower in conv["summary"].lower():
            match = True
        
        # Text search in metadata
        if query_lower in json.dumps(conv.get("metadata", {})).lower():
            match = True
        
        if match:
            results.append(conv)
    
    return results

def get_conversation(conv_id: str) -> Optional[str]:
    """Retrieve full conversation by ID"""
    index = load_index()
    
    for conv in index["conversations"]:
        if conv["id"] == conv_id:
            filepath = ARCHIVE_DIR / conv["file"]
            if filepath.exists():
                return filepath.read_text()
    
    return None

def list_topics() -> Dict[str, int]:
    """List all topics with conversation counts"""
    index = load_index()
    return {topic: len(conv_ids) for topic, conv_ids in index["topics"].items()}

def main():
    """CLI interface"""
    if len(sys.argv) < 2:
        print("Usage: conversation-archiver.py <command> [args]")
        print("Commands:")
        print("  archive <messages_json> [topic] [summary]")
        print("  search <query> [topic]")
        print("  get <conv_id>")
        print("  topics")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "archive":
        if len(sys.argv) < 3:
            print("Usage: archive <messages_json> [topic] [summary]")
            sys.exit(1)
        
        messages_json = sys.argv[2]
        messages = json.loads(messages_json)
        topic = sys.argv[3] if len(sys.argv) > 3 else None
        summary = sys.argv[4] if len(sys.argv) > 4 else None
        
        filename = archive_conversation(messages, topic, summary)
        print(f"Archived: {filename}")
    
    elif command == "search":
        if len(sys.argv) < 3:
            print("Usage: search <query> [topic]")
            sys.exit(1)
        
        query = sys.argv[2]
        topic = sys.argv[3] if len(sys.argv) > 3 else None
        
        results = search_conversations(query, topic)
        print(json.dumps(results, indent=2))
    
    elif command == "get":
        if len(sys.argv) < 3:
            print("Usage: get <conv_id>")
            sys.exit(1)
        
        conv_id = sys.argv[2]
        content = get_conversation(conv_id)
        
        if content:
            print(content)
        else:
            print(f"Conversation {conv_id} not found")
    
    elif command == "topics":
        topics = list_topics()
        print(json.dumps(topics, indent=2))
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()
