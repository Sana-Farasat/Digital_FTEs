# Personal AI Employee - Silver Tier

**Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.**

Enhanced AI Employee with Gmail automation, LinkedIn posting, WhatsApp monitoring, and advanced approval workflows.

---

## 🏆 Silver Tier Achievements

**Estimated Setup Time:** 20-30 hours

### Completed Deliverables

- [x] All Bronze requirements
- [x] Two or more Watcher scripts (Gmail + WhatsApp + LinkedIn)
- [x] LinkedIn auto-posting for business lead generation
- [x] Claude reasoning loop with Plan.md creation
- [x] Email MCP server for sending emails
- [x] Human-in-the-loop approval workflow
- [x] Basic scheduling via Task Scheduler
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
│   │   └── Plan_Template.md    # Template for new plans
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
├── setup_scheduler.bat         # Windows Task Scheduler setup ✅ NEW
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

### 1. Install Dependencies

```bash
cd "silver tier"

# Install Python dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install

# Install Email MCP dependencies
cd scripts\email-mcp
npm install
cd ..\..
```

### 2. Configure Environment

```bash
# Copy environment template
copy .env.example .env

# Edit .env with your credentials
# NEVER commit .env to version control!
```

### 3. Set Up Gmail API

**For Gmail Watcher (reading emails):**

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download `credentials.json` to `scripts/` folder

**For Email MCP (sending emails):**

```bash
cd scripts\email-mcp
npm install
node authenticate.js
cd ..\..
```

### 4. Set Up WhatsApp Web

The WhatsApp watcher uses WhatsApp Web. First run will require QR scan:

```bash
# Run once to authenticate
python scripts\whatsapp_watcher.py
```

A screenshot will be saved if QR scan is needed. Scan with your phone, then the session will be saved.

### 5. Initialize Obsidian Vault

1. Open Obsidian
2. Click "Open folder as vault"
3. Select `AI_Employee_Vault/` folder
4. Review Dashboard.md, Company_Handbook.md, Business_Goals.md

### 6. Start the System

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

### 7. Set Up Scheduling (Optional)

For automatic operation:

```bash
# Run as Administrator
setup_scheduler.bat
```

Then configure tasks in Task Scheduler for continuous operation.

### 8. Test with Claude Code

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

## 📋 New Silver Tier Components

### 1. WhatsApp Watcher (`whatsapp_watcher.py`)

Monitors WhatsApp Web for urgent messages.

**Features:**
- Detects keywords: urgent, asap, invoice, payment, help
- Creates action files in `/Needs_Action/`
- Saves browser session for persistent login
- Priority tagging (high/normal)

**Usage:**
```bash
python scripts/whatsapp_watcher.py
```

**Environment:**
- `WHATSAPP_SESSION_PATH`: Session storage (default: `./whatsapp_session`)
- `CHECK_INTERVAL`: Polling interval (default: 60s)
- `DRY_RUN`: Test mode (default: false)

---

### 2. LinkedIn Automation (`linkedin_automation.py`)

Posts content and engages on LinkedIn for business growth.

**Features:**
- Post content with hashtags
- Engage with feed (like/comment)
- Send connection requests
- Search for leads
- Daily activity tracking

**Usage:**
```bash
# Post content
python scripts/linkedin_automation.py post \
  --content "Your post content here" \
  --hashtags "AI,Automation,Business"

# Engage with network
python scripts/linkedin_automation.py engage \
  --likes 5 --comments 2

# Send connection request
python scripts/linkedin_automation.py connect \
  --profile "https://linkedin.com/in/username" \
  --message "Hi, I'd like to connect..."

# Search for leads
python scripts/linkedin_automation.py search \
  --query "AI consultants" --type "people"
```

**Daily Limits (to stay compliant):**
- Posts: 2/day
- Likes: 50/day
- Comments: 20/day
- Connection requests: 20/day

---

### 3. LinkedIn Auto-Poster (`auto_linkedin.py`) ✨ NEW

Automatically posts scheduled LinkedIn content with human-in-the-loop approval.

**Features:**
- Monitors `Content/Scheduled_Posts.json` for scheduled posts
- Detects approved posts in `/Approved/` folder
- Executes LinkedIn automation at scheduled times
- Dry-run mode enabled by default (SAFE)
- Full audit logging

**Usage:**
```bash
# Terminal 5: Start auto-poster
python scripts/auto_linkedin.py
```

**Safety Features:**
- ✅ Dry-run mode ON by default
- ✅ Human approval required
- ✅ Daily limits enforced
- ✅ Full logging to `/Logs/`

**To enable real posting:** Set `DRY_RUN=false` in `.env`

**See:** [LINKEDIN_AUTOPOST_SETUP.md](./LINKEDIN_AUTOPOST_SETUP.md) for complete guide

---

### 4. Plan.md Creation (Orchestrator)

Automatically creates structured plans for each task.

**How it works:**
1. File appears in `/Needs_Action/`
2. Orchestrator reads file type and priority
3. Creates `PLAN_{type}_{name}_{timestamp}.md` in `/Plans/`
4. Includes suggested steps based on task type
5. Claude updates and executes the plan

**Plan Template:**
```markdown
---
created: 2026-03-23T10:00:00
status: pending
task_type: email_triage
source_file: EMAIL_abc123_Invoice.md
priority: high
---

## Objective

Process invoice email from Client A

## Steps

- [ ] Read email content and identify sender intent
- [ ] Categorize email (urgent/important/normal)
- [ ] Check Company Handbook for response thresholds
- [ ] Draft response or create approval request
- [ ] Mark email as processed
- [ ] Log action and update Dashboard
```

---

### 4. Email MCP Server (`scripts/email-mcp/`)

Send emails via Gmail API through Claude Code.

**Setup:**
```bash
cd scripts/email-mcp
npm install
node authenticate.js  # One-time OAuth
cd ..\..
```

**Tools:**
- `send_email`: Send email immediately
- `draft_email`: Create draft for approval
- `check_auth`: Verify authentication

**Usage with Claude:**
```bash
claude -p "Use email-mcp to send email:
  To: client@example.com
  Subject: Invoice #123
  Body: Dear Client, Please find attached..."
```

---

### 5. Approval Handler (`approval_handler.py`)

Manages human-in-the-loop approval workflow.

**Features:**
- Monitors `/Pending_Approval/` folder
- Sends email notifications
- Enforces expiration policies
- Logs all approvals/rejections
- Updates Dashboard

**Usage:**
```bash
python scripts/approval_handler.py
```

**Approval Workflow:**
1. AI creates file in `/Pending_Approval/`
2. Handler notifies human
3. Human moves to `/Approved/` or `/Rejected/`
4. Handler executes approved actions
5. Logs action and updates history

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
- LinkedIn connection requests (optional)
- Any irreversible action
- Actions outside defined rules

### Audit Logging

All actions logged to `/Logs/YYYY-MM-DD.json`:
```json
{
  "timestamp": "2026-03-23T10:30:00Z",
  "action_type": "email_send",
  "actor": "ai_employee",
  "target": "client@example.com",
  "approval_status": "approved",
  "result": "success"
}
```

---

## 📖 Usage Guide

### Processing Flow (Silver Tier)

1. **Watcher** detects new Gmail/WhatsApp message
2. Creates action file in `/Needs_Action/`
3. **Orchestrator** creates `PLAN_*.md` in `/Plans/`
4. **Orchestrator** triggers Claude Code
5. **Claude** reads plan, updates with progress
6. **Claude** executes non-sensitive actions via MCP
7. **Claude** creates approval request for sensitive actions
8. **Approval Handler** notifies human
9. **Human** reviews and approves/rejects
10. **Orchestrator** executes approved actions
11. **Claude** updates Dashboard, moves files to `/Done/`

### Common Commands

```bash
# Check system status
python scripts/verify.py

# Start all components
python scripts/orchestrator.py
python scripts/gmail_watcher.py
python scripts/whatsapp_watcher.py
python scripts/approval_handler.py

# Terminal 5: Start LinkedIn Auto-Poster (NEW!)
python scripts/auto_linkedin.py

# Or use batch file
start_linkedin_autoposter.bat

# LinkedIn posting (manual)
python scripts/linkedin_automation.py post \
  --content "Just completed a great project!" \
  --hashtags "AI,Automation"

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
| `GMAIL_CREDENTIALS_PATH` | Path to credentials.json | `./credentials.json` |
| `WHATSAPP_SESSION_PATH` | WhatsApp session storage | `./whatsapp_session` |
| `CHECK_INTERVAL` | Watcher polling interval | `60` |
| `DRY_RUN` | Test mode (no actions) | `false` |
| `MAX_ITERATIONS` | Max Ralph Wiggum loops | `10` |
| `CLAUDE_MODEL` | Claude model to use | `claude-3-5-sonnet-20241022` |
| `NOTIFICATION_EMAIL` | Email for approvals | (none) |
| `APPROVAL_EXPIRY_HOURS` | Hours before expiry | `24` |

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

### Test WhatsApp Watcher

```bash
# First run will require QR scan
python scripts/whatsapp_watcher.py
```

### Test LinkedIn Automation (Dry Run)

```bash
python scripts/linkedin_automation.py post \
  --content "Test post" \
  --hashtags "Test" \
  --dry-run
```

### Test Email MCP

```bash
cd scripts/email-mcp
node authenticate.js  # If not done
node index.js         # Start server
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

### Optional Enhancements

- [ ] Facebook/Instagram integration (Gold tier)
- [ ] Twitter/X integration (Gold tier)
- [ ] Odoo accounting integration (Gold tier)
- [ ] Ralph Wiggum persistence loop
- [ ] Weekly CEO Briefing automation

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Gmail API auth fails | Ensure credentials.json is valid and OAuth consent screen configured |
| WhatsApp QR not scanning | Run watcher once, scan QR, session will be saved |
| LinkedIn automation fails | Check browser session, re-login if needed |
| Email MCP not sending | Run `node authenticate.js` to set up OAuth |
| Plans not creating | Check orchestrator logs, ensure Plans folder exists |
| Approvals not notifying | Set `NOTIFICATION_EMAIL` environment variable |

---

## 📚 Resources

- [Claude Code Documentation](https://platform.claude.com/docs)
- [Obsidian Help](https://help.obsidian.md)
- [Model Context Protocol](https://modelcontextprotocol.io)
- [Gmail API Quickstart](https://developers.google.com/gmail/api/quickstart)
- [Playwright Documentation](https://playwright.dev)
- [LinkedIn Automation Best Practices](https://www.linkedin.com/help/linkedin/answer/a542685)
- [Personal AI Employee Hackathon Doc](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)

---

## 📝 License & Credits

**Hackathon Project:** Personal AI Employee Hackathon 0
**Tier:** Silver
**Version:** 0.2.0
**Created:** 2026-03-23

Based on the [Personal AI Employee Hackathon 0](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md) blueprint.

---

*Built with ❤️ using Claude Code, Obsidian, Python, and Playwright*

**Next Tier:** [Gold Tier](../gold%20tier/) - Full autonomous operation with Odoo integration and social media cross-posting
