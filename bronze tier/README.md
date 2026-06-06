# Personal AI Employee - Bronze Tier

**Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.**

A comprehensive architectural blueprint and implementation for building a "Digital FTE" (Full-Time Equivalent) - an AI agent that proactively manages personal and business affairs 24/7 using **Claude Code** as the executor and **Obsidian** as the management dashboard.

---

## 🏆 Bronze Tier Achievement

**Estimated Setup Time:** 8-12 hours

### Completed Deliverables

- [x] Obsidian vault with Dashboard.md and Company_Handbook.md
- [x] One working Watcher script (Gmail)
- [x] Claude Code successfully reading from and writing to the vault
- [x] Basic folder structure: /Inbox, /Needs_Action, /Done
- [x] All AI functionality implemented as Agent Skills

---

## 📁 Project Structure

```
bronze-tier/
├── AI_Employee_Vault/          # Obsidian vault (your AI's memory)
│   ├── Dashboard.md            # Real-time status dashboard
│   ├── Company_Handbook.md     # Rules of engagement
│   ├── Business_Goals.md       # Q1 2026 objectives
│   ├── Inbox/                  # Raw incoming items
│   ├── Needs_Action/           # Items requiring processing
│   ├── Plans/                  # Action plans created by AI
│   ├── Pending_Approval/       # Awaiting human decision
│   ├── Approved/               # Approved actions (triggers execution)
│   ├── Rejected/               # Declined actions
│   ├── Done/                   # Completed items
│   ├── Logs/                   # Action audit logs
│   ├── Accounting/             # Financial records
│   ├── Briefings/              # CEO briefings
│   └── Invoices/               # Generated invoices
│
├── scripts/                    # Python automation scripts
│   ├── base_watcher.py         # Abstract watcher template
│   ├── gmail_watcher.py        # Gmail monitoring script
│   ├── orchestrator.py         # Master coordination process
│   └── ralph_wiggum.py         # Persistence loop plugin
│
├── .qwen/
│   └── skills/
│       ├── ai-employee-core/   # AI Employee skills
│       └── browsing-with-playwright/  # Browser automation
│
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
└── README.md                  # This file
```

---

## 🚀 Quick Start

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| [Python](https://www.python.org/downloads/) | 3.13+ | Automation scripts |
| [Node.js](https://nodejs.org/) | v24+ LTS | MCP servers |
| [Claude Code](https://claude.com/claude-code) | Latest | AI reasoning engine |
| [Obsidian](https://obsidian.md/download) | v1.10.6+ | Knowledge base |
| [GitHub Desktop](https://desktop.github.com/) | Latest | Version control |

### 1. Install Dependencies

```bash
cd "bronze tier"
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy environment template
copy .env.example .env

# Edit .env with your credentials
# NEVER commit .env to version control!
```

### 3. Set Up Gmail API (for Gmail Watcher)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download `credentials.json` to `scripts/` folder

### 4. Initialize Obsidian Vault

1. Open Obsidian
2. Click "Open folder as vault"
3. Select `AI_Employee_Vault/` folder
4. Review Dashboard.md, Company_Handbook.md, Business_Goals.md

### 5. Start the System

```bash
# Terminal 1: Start Orchestrator
python scripts/orchestrator.py

# Terminal 2: Start Gmail Watcher (after OAuth setup)
python scripts/gmail_watcher.py
```

### 6. Test with Claude Code

```bash
cd AI_Employee_Vault
claude -p "Read the Company Handbook and process any files in Needs_Action"
```

---

## 🏗️ Architecture

### Perception → Reasoning → Action

```
┌─────────────────────────────────────────────────────────┐
│                    EXTERNAL SOURCES                      │
│         Gmail │ WhatsApp │ Bank APIs │ Files            │
└────────┬────────────────┬─────────────────┬─────────────┘
         │                │                 │
         ▼                ▼                 ▼
┌─────────────────────────────────────────────────────────┐
│                 PERCEPTION LAYER (Watchers)             │
│   GmailWatcher │ WhatsAppWatcher │ FilesystemWatcher    │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│              OBSIDIAN VAULT (Memory/GUI)                │
│   Dashboard.md │ Company_Handbook.md │ Business_Goals.md│
│   /Needs_Action │ /Plans │ /Pending_Approval │ /Done    │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│              REASONING LAYER (Claude Code)              │
│         Read → Think → Plan → Write → Approve           │
└─────────────────────────┬───────────────────────────────┘
                          │
              ┌───────────┴───────────┐
              ▼                       ▼
┌─────────────────────┐   ┌─────────────────────────────┐
│  HUMAN-IN-THE-LOOP  │   │       ACTION LAYER          │
│  Review & Approve   │   │    MCP Servers              │
└─────────────────────┘   │  Email │ Browser │ Payment  │
                          └─────────────────────────────┘
```

---

## 📋 Core Components

### Watchers (Perception)

Lightweight Python scripts that monitor external systems:

| Watcher | Status | Monitors |
|---------|--------|----------|
| GmailWatcher | ✅ Ready | Gmail for unread/important messages |
| WhatsAppWatcher | ⚪ TODO | WhatsApp Web for urgent messages |
| FilesystemWatcher | ⚪ TODO | Drop folder for new files |

**Watcher Pattern:**
1. Poll external source every N seconds
2. Detect new items (not previously processed)
3. Create action file in `/Needs_Action/`
4. Mark item as processed

### Orchestrator (Coordination)

Master process that:
- Monitors `/Needs_Action/` for new files
- Triggers Claude Code for processing
- Manages approval workflow
- Updates Dashboard.md
- Logs all actions

### Ralph Wiggum Hook (Persistence)

Stop hook pattern that:
- Intercepts Claude Code exit
- Re-injects prompt if task incomplete
- Continues until all work is done
- Tracks iteration count

### Agent Skills (Competencies)

Pre-defined skills in `.qwen/skills/`:
- `ai-employee-core`: Core AI Employee competencies
- `browsing-with-playwright`: Browser automation

---

## 🔐 Security

### Credential Management

- **NEVER** store credentials in vault files
- Use environment variables (`.env`)
- Use Windows Credential Manager for passwords
- Rotate credentials monthly

### Human-in-the-Loop

Approval required for:
- Payments ≥ $100 or to new payees
- Emails to unknown contacts
- Any irreversible action
- Actions outside defined rules

**Approval Workflow:**
1. AI creates file in `/Pending_Approval/`
2. Human reviews and moves to `/Approved/` or `/Rejected/`
3. AI executes only if moved to `/Approved/`
4. Action logged to `/Logs/`

### Audit Logging

All actions logged to `/Logs/YYYY-MM-DD.json`:
```json
{
  "timestamp": "2026-03-17T10:30:00Z",
  "action_type": "email_send",
  "actor": "ai_employee",
  "target": "client@example.com",
  "approval_status": "approved",
  "result": "success"
}
```

---

## 📖 Usage Guide

### Processing Flow

1. **Watcher** detects new Gmail message
2. Creates `EMAIL_{id}_{subject}.md` in `/Needs_Action/`
3. **Orchestrator** triggers Claude Code
4. **Claude** reads file, creates plan in `/Plans/`
5. **Claude** executes non-sensitive actions
6. **Claude** creates approval request for sensitive actions
7. **Human** reviews and approves/rejects
8. **Orchestrator** executes approved actions
9. **Claude** updates Dashboard, moves files to `/Done/`

### Common Commands

```bash
# Check system status
python scripts/verify.py

# Start all components
python scripts/orchestrator.py
python scripts/gmail_watcher.py

# Process files manually
cd AI_Employee_Vault
claude -p "Process all files in Needs_Action"

# Generate weekly briefing
claude -p "Generate weekly CEO briefing for Business_Goals.md"
```

### Dashboard Status Indicators

| Icon | Meaning |
|------|---------|
| 🟢 | Running normally |
| 🟡 | Initializing / Warning |
| 🔴 | Stopped / Error |
| ⚪ | Not configured |

---

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `VAULT_PATH` | Path to Obsidian vault | `../AI_Employee_Vault` |
| `GMAIL_CREDENTIALS_PATH` | Path to Gmail credentials.json | `./credentials.json` |
| `CHECK_INTERVAL` | Seconds between watcher checks | `120` |
| `DRY_RUN` | If true, no external actions | `false` |
| `MAX_ITERATIONS` | Max Ralph Wiggum iterations | `10` |
| `CLAUDE_MODEL` | Claude model to use | `claude-3-5-sonnet-20241022` |

---

## 🧪 Testing

### Verify Installation

```bash
python scripts/verify.py
```

### Test Gmail Watcher (Dry Run)

```bash
cd scripts
set DRY_RUN=true
python gmail_watcher.py
```

### Test Orchestrator

```bash
# Create test file in Needs_Action
echo "Test message" > AI_Employee_Vault/Needs_Action/TEST.md

# Run orchestrator
python scripts/orchestrator.py
```

---

## 📈 Next Tiers

### Silver Tier (Next)

- [ ] Two or more Watcher scripts
- [ ] Auto-post to LinkedIn
- [ ] Plan.md creation by Claude
- [ ] One working MCP server
- [ ] Human-in-the-loop approval workflow
- [ ] Basic scheduling via cron/Task Scheduler

### Gold Tier (Future)

- [ ] Full cross-domain integration
- [ ] Odoo accounting integration
- [ ] Social media integrations
- [ ] Multiple MCP servers
- [ ] Weekly CEO Briefing generation
- [ ] Ralph Wiggum loop for autonomous tasks

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Gmail API auth fails | Ensure credentials.json is in scripts/ and OAuth consent screen is configured |
| Orchestrator not starting | Check vault path exists and is accessible |
| Claude Code not found | Install: `npm install -g @anthropic/claude-code` |
| Files not moving to Done | Check file permissions on vault folder |
| Dashboard not updating | Ensure orchestrator is running |

---

## 📚 Resources

- [Claude Code Documentation](https://platform.claude.com/docs)
- [Obsidian Help](https://help.obsidian.md)
- [Model Context Protocol](https://modelcontextprotocol.io)
- [Gmail API Quickstart](https://developers.google.com/gmail/api/quickstart)
- [Personal AI Employee Hackathon Doc](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)

---

## 📝 License & Credits

**Hackathon Project:** Personal AI Employee Hackathon 0  
**Tier:** Bronze  
**Version:** 0.1.0  
**Created:** 2026-03-17

Based on the [Personal AI Employee Hackathon 0](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md) blueprint.

---

*Built with ❤️ using Claude Code, Obsidian, and Python*
