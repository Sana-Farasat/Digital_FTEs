# Personal AI Employee - Silver Tier

**Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.**

Enhanced AI Employee with Gmail automation, LinkedIn posting, WhatsApp monitoring, and advanced approval workflows.

---

## 🏆 Silver Tier Achievement

**Estimated Setup Time:** 20-30 hours

### Completed Deliverables

- [x] All Bronze requirements
- [x] Two or more Watcher scripts (Gmail + WhatsApp + LinkedIn)
- [x] Automatically Post on LinkedIn about business to generate sales
- [x] Claude reasoning loop that creates Plan.md files
- [x] One working MCP server for external action (Email MCP)
- [x] Human-in-the-loop approval workflow
- [x] Basic scheduling via cron or Task Scheduler
- [x] All AI functionality implemented as Agent Skills

---

## 📁 Project Structure

```
silver-tier/
├── AI_Employee_Vault/          # Obsidian vault (your AI's memory)
│   ├── Dashboard.md            # Real-time status dashboard
│   ├── Company_Handbook.md     # Rules of engagement
│   ├── Business_Goals.md       # Q1 2026 objectives
│   ├── Inbox/                  # Raw incoming items
│   ├── Needs_Action/           # Items requiring processing
│   ├── Plans/                  # Action plans (auto-generated)
│   ├── Pending_Approval/       # Awaiting human decision
│   ├── Approved/               # Approved actions
│   ├── Rejected/               # Declined actions
│   ├── Done/                   # Completed items
│   ├── Logs/                   # Action audit logs
│   ├── Accounting/             # Financial records
│   ├── Briefings/              # CEO briefings
│   └── Invoices/               # Generated invoices
│
├── scripts/                    # Python automation scripts
│   ├── base_watcher.py         # Abstract watcher template
│   ├── gmail_watcher.py        # Gmail monitoring ✅
│   ├── whatsapp_watcher.py     # WhatsApp monitoring ✅ NEW
│   ├── linkedin_automation.py  # LinkedIn posting/engagement ✅ NEW
│   ├── orchestrator.py         # Master coordination (with Plan.md) ✅
│   ├── approval_handler.py     # Approval workflow ✅ NEW
│   ├── ralph_wiggum.py         # Persistence loop plugin
│   └── email-mcp/              # Email MCP server ✅ NEW
│       ├── index.js            # MCP server implementation
│       ├── authenticate.js     # Gmail OAuth setup
│       └── package.json        # Dependencies
│
├── .qwen/
│   └── skills/
│       ├── ai-employee-core/   # Core skills (updated for Silver) ✅
│       ├── browsing-with-playwright/  # Browser automation
│       └── linkedin-automation/  # LinkedIn skills ✅ NEW
│
├── requirements.txt            # Python dependencies
├── mcp.json                    # MCP server configuration ✅ NEW
├── setup_silver.bat            # Quick setup script ✅ NEW
├── setup_scheduler.bat         # Task Scheduler setup ✅ NEW
├── verify.py                   # Verification script ✅ NEW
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
| [Playwright](https://playwright.dev) | Latest | Browser automation |

### 1. Quick Setup

```bash
# Run the setup script
setup_silver.bat
```

This will:
- Install Python dependencies
- Install Playwright browsers
- Install Email MCP dependencies
- Create .env file
- Create required folders
- Run verification

### 2. Set Up Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download `credentials.json` to `scripts/` folder

### 3. Authenticate Email MCP

```bash
cd scripts\email-mcp
node authenticate.js
```

### 4. Start the System

```bash
# Terminal 1: Start Orchestrator
python scripts/orchestrator.py

# Terminal 2: Start Gmail Watcher
python scripts/gmail_watcher.py

# Terminal 3: Start WhatsApp Watcher
python scripts/whatsapp_watcher.py

# Terminal 4: Start Approval Handler
python scripts/approval_handler.py
```

### 5. Test with Claude Code

```bash
cd AI_Employee_Vault
claude -p "Read the Company Handbook and process any files in Needs_Action"
```

---

## 🏗️ Architecture

### Silver Tier Flow

```
┌─────────────────────────────────────────────────────────┐
│                    EXTERNAL SOURCES                      │
│    Gmail │ WhatsApp │ LinkedIn │ Bank APIs │ Files     │
└────┬──────────┬───────────┬──────────────┬─────────────┘
     │          │           │              │
     ▼          ▼           ▼              ▼
┌─────────────────────────────────────────────────────────┐
│              PERCEPTION LAYER (Watchers)                │
│  GmailWatcher │ WhatsAppWatcher │ LinkedInAutomation    │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│           OBSIDIAN VAULT (Memory/GUI + Plans)           │
│  Dashboard.md │ Company_Handbook.md │ Business_Goals.md │
│  /Needs_Action │ /Plans (auto-gen) │ /Pending_Approval  │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│           REASONING LAYER (Claude Code + Plan.md)       │
│    Read → Think → Plan → Execute → Approve → Log        │
└─────────────────────────┬───────────────────────────────┘
                          │
              ┌───────────┴───────────┐
              ▼                       ▼
┌─────────────────────┐   ┌─────────────────────────────┐
│  HUMAN-IN-THE-LOOP  │   │      ACTION LAYER (MCP)     │
│  Approval Handler   │   │  Email MCP │ Browser MCP    │
│  Review & Approve   │   │  LinkedIn │ Payments        │
└─────────────────────┘   └─────────────────────────────┘
```

---

## 📋 New Silver Tier Features

### 1. WhatsApp Watcher

Monitors WhatsApp Web for urgent messages with keywords like "urgent", "asap", "invoice", "payment".

### 2. LinkedIn Automation

- Post content with hashtags for business lead generation
- Engage with network (like/comment)
- Send personalized connection requests
- Search for potential leads
- Daily activity tracking to stay within limits

### 3. Plan.md Auto-Creation

Orchestrator automatically creates structured plans for each task with:
- Task type detection
- Priority tagging
- Suggested steps based on task type
- Progress tracking with checkboxes

### 4. Email MCP Server

Send emails via Gmail API through Claude Code with:
- OAuth 2.0 authentication
- Draft mode for approval workflow
- Attachment support (future)

### 5. Approval Handler

Manages human-in-the-loop workflow:
- Monitors `/Pending_Approval/` folder
- Sends email notifications
- Enforces expiration policies
- Maintains approval history
- Updates Dashboard

### 6. Windows Task Scheduler

Automated scheduling for:
- Continuous watcher operation
- Daily LinkedIn engagement (Mon/Wed/Fri 9 AM)
- Weekly CEO Briefing (Monday 7 AM)

---

## 🔐 Security

### Credential Management

- **NEVER** store credentials in vault files
- Use environment variables (`.env`)
- Use Windows Credential Manager for passwords
- Rotate credentials monthly

### Human-in-the-Loop

**Approval Required For:**
- Payments ≥ $100 or to new payees
- Emails to unknown contacts
- Any irreversible action
- Actions outside defined rules

### Audit Logging

All actions logged to `/Logs/YYYY-MM-DD.json` for complete audit trail.

---

## 📖 Usage Guide

### Processing Flow

1. **Watcher** detects new Gmail/WhatsApp message
2. Creates action file in `/Needs_Action/`
3. **Orchestrator** creates `PLAN_*.md` in `/Plans/`
4. **Claude** reads plan and executes steps
5. **Approval Handler** manages sensitive actions
6. **Claude** updates Dashboard and moves to `/Done/`

### Common Commands

```bash
# Verify installation
python verify.py

# Start all components
python scripts/orchestrator.py
python scripts/gmail_watcher.py
python scripts/whatsapp_watcher.py
python scripts/approval_handler.py

# LinkedIn posting
python scripts/linkedin_automation.py post ^
  --content "Just completed a great project!" ^
  --hashtags "AI,Automation"

# Process files manually
cd AI_Employee_Vault
claude -p "Process all files in Needs_Action"
```

---

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `VAULT_PATH` | Path to Obsidian vault | `../AI_Employee_Vault` |
| `GMAIL_CREDENTIALS_PATH` | Path to credentials.json | `./credentials.json` |
| `WHATSAPP_SESSION_PATH` | WhatsApp session storage | `./whatsapp_session` |
| `CHECK_INTERVAL` | Watcher polling interval | `60` |
| `DRY_RUN` | Test mode (no actions) | `false` |
| `NOTIFICATION_EMAIL` | Email for approvals | (none) |
| `APPROVAL_EXPIRY_HOURS` | Hours before expiry | `24` |

---

## 🧪 Testing

```bash
# Verify installation
python verify.py

# Test Gmail Watcher (Dry Run)
set DRY_RUN=true
python scripts/gmail_watcher.py

# Test LinkedIn (Dry Run)
python scripts/linkedin_automation.py post ^
  --content "Test" --hashtags "Test" --dry-run
```

---

## 📈 Silver Tier Checklist

### Core Requirements

- [x] All Bronze requirements complete
- [x] Gmail Watcher operational
- [x] WhatsApp Watcher operational
- [x] LinkedIn Automation working
- [x] Plan.md auto-creation
- [x] Email MCP server configured
- [x] Approval Handler running
- [x] Task Scheduler configured

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Gmail API auth fails | Check credentials.json and OAuth consent screen |
| WhatsApp QR not scanning | Run watcher once, scan QR, session saves |
| LinkedIn automation fails | Check browser session, re-login if needed |
| Email MCP not sending | Run `node scripts/email-mcp/authenticate.js` |
| Plans not creating | Check orchestrator logs, ensure Plans folder exists |

---

## 📚 Resources

- [Claude Code Documentation](https://platform.claude.com/docs)
- [Obsidian Help](https://help.obsidian.md)
- [Model Context Protocol](https://modelcontextprotocol.io)
- [Gmail API Quickstart](https://developers.google.com/gmail/api/quickstart)
- [Playwright Documentation](https://playwright.dev)
- [Hackathon Blueprint](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)

---

## 📝 License & Credits

**Hackathon Project:** Personal AI Employee Hackathon 0
**Tier:** Silver ✅
**Version:** 0.2.0
**Created:** 2026-03-23

Based on the [Personal AI Employee Hackathon 0](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md) blueprint.

---

*Built with ❤️ using Claude Code, Obsidian, Python, and Playwright*

**Next Tier:** Gold Tier - Full autonomous operation with Odoo integration
