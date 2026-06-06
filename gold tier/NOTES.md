# 📝 Gold Tier AI Employee - Complete Notes & Commands

**Quick Reference for Future Use**

---

## 🚀 Quick Start

### Start All Services
```bash
start_gold_tier.bat
```

### Stop All Services
- Close all terminal windows or press `Ctrl+C` in each

---

## 📦 Installation Checklist

### Prerequisites
- [ ] Python 3.13+ installed
- [ ] Node.js v24+ LTS installed
- [ ] PostgreSQL 15 installed
- [ ] Odoo Community 19 installed
- [ ] Playwright installed (`playwright install`)

### Database Setup
```bash
# Connect to PostgreSQL
"C:\Program Files\PostgreSQL\15\bin\psql.exe" -U postgres
# Password: postgres123

# Create user and database
CREATE USER odoo WITH PASSWORD 'odoo123';
CREATE DATABASE odoo OWNER odoo;
GRANT ALL PRIVILEGES ON DATABASE odoo TO odoo;
\q
```

### Odoo Setup
- [ ] Odoo running at: http://localhost:8069
- [ ] Database created: `odoo`
- [ ] Admin login working

### MCP Servers
- [ ] Odoo MCP: http://localhost:3000
- [ ] Facebook MCP: http://localhost:3001
- [ ] Twitter MCP: http://localhost:3002

---

## 🔑 Credentials Reference

| Service | Username | Password/Token |
|---------|----------|----------------|
| PostgreSQL | `postgres` | `postgres123` |
| Odoo DB User | `odoo` | `odoo123` |
| Odoo Admin | `admin` | `admin123` |
| Facebook | - | `FB_ACCESS_TOKEN` (in .env) |
| Twitter | - | `API_KEY + SECRETS` (in .env) |
| LinkedIn | - | Browser Session (saved) |

⚠️ **Never commit `.env` file!**

---

## 🗂️ Important File Paths

| Component | Path |
|-----------|------|
| PostgreSQL | `C:\Program Files\PostgreSQL\15\` |
| Odoo | `C:\Odoo\` |
| Gold Tier Project | `C:\Spec Kit Plus\hackathon_00\gold tier\` |
| Odoo MCP | `...\mcp-odoo-adv\` |
| Facebook MCP | `...\mcp-facebook\` |
| Twitter MCP | `...\mcp-twitter\` |
| LinkedIn Session | `...\linkedin_session\` |
| AI Employee Vault | `...\AI_Employee_Vault\` |

---

## 📋 Essential Commands

### PostgreSQL Commands
```bash
# Connect as postgres
"C:\Program Files\PostgreSQL\15\bin\psql.exe" -U postgres

# Connect as odoo user
"C:\Program Files\PostgreSQL\15\bin\psql.exe" -U odoo -d odoo

# List databases
\l

# Exit
\q

# Start PostgreSQL service
net start postgresql-x64-15

# Check service status
sc query postgresql-x64-15
```

### Odoo Commands
```bash
# Start Odoo
odoo --db-filter=odoo

# Start with config
odoo --config C:\Odoo\odoo.conf

# Check if running
netstat -ano | findstr :8069

# Kill process (replace PID)
taskkill /PID <PID> /F
```

### MCP Server Commands
```bash
# Start Odoo MCP
cd "C:\Spec Kit Plus\hackathon_00\gold tier\mcp-odoo-adv"
node index.js

# Start Facebook MCP
cd "C:\Spec Kit Plus\hackathon_00\gold tier\mcp-facebook"
node index.js

# Start Twitter MCP
cd "C:\Spec Kit Plus\hackathon_00\gold tier\mcp-twitter"
node index.js
```

### AI Employee Commands
```bash
# Navigate to project
cd "C:\Spec Kit Plus\hackathon_00\gold tier"

# Start orchestrator
python scripts/orchestrator.py

# Start Gmail watcher
python scripts/gmail_watcher.py

# Start WhatsApp watcher
python scripts/whatsapp_watcher.py

# Start LinkedIn auto-poster
python scripts/auto_linkedin.py

# Start approval handler
python scripts/approval_handler.py

# Test Odoo integration
python test_odoo_integration.py

# Post to all social media
python scripts/social_poster.py "Your content here"

# Verify installation
python verify.py
```

---

## 🔗 LinkedIn Automation

### Session Setup (First Time Only)
```bash
# Disable dry run
$env:DRY_RUN = "false"

# Run to trigger login
python scripts\linkedin_automation.py post ^
  --content "Test session setup" ^
  --hashtags "Test" ^
  --session-path .\linkedin_session

# Browser opens → Login to LinkedIn
# Session saves automatically
# Press Ctrl+C to stop

# Re-enable dry run
$env:DRY_RUN = "true"
```

### Manual Posting
```bash
# Post content
python scripts\linkedin_automation.py post ^
  --content "Your post content here" ^
  --hashtags "AI,Automation,Business" ^
  --session-path .\linkedin_session

# Engage with feed
python scripts\linkedin_automation.py engage ^
  --likes 5 --comments 2

# Send connection request
python scripts\linkedin_automation.py connect ^
  --profile "https://linkedin.com/in/username" ^
  --message "Hi, I'd like to connect..."

# Search for leads
python scripts\linkedin_automation.py search ^
  --query "AI consultants" --type "people"
```

### Auto-Poster
```bash
# Start auto-poster (checks every 60 seconds)
python scripts\auto_linkedin.py

# Enable real posting
$env:DRY_RUN = "false"
python scripts\auto_linkedin.py
```

### Daily Limits
| Action | Limit |
|--------|-------|
| Posts | 2/day |
| Likes | 50/day |
| Comments | 20/day |
| Connections | 20/day |

---

## 📁 Batch Files

### start_gold_tier.bat
```batch
@echo off
echo Starting Gold Tier AI Employee...
echo.

echo [1/6] Starting Odoo MCP Server...
start "Odoo MCP" cmd /k "cd mcp-odoo-adv && node index.js"
timeout /t 2

echo [2/6] Starting Facebook/Instagram MCP...
start "Facebook MCP" cmd /k "cd mcp-facebook && node index.js"
timeout /t 2

echo [3/6] Starting Twitter/X MCP...
start "Twitter MCP" cmd /k "cd mcp-twitter && node index.js"
timeout /t 2

echo [4/6] Starting Orchestrator...
start "Orchestrator" cmd /k "python scripts/orchestrator.py"
timeout /t 2

echo [5/6] Starting Gmail Watcher...
start "Gmail Watcher" cmd /k "python scripts/gmail_watcher.py"
timeout /t 2

echo [6/6] Starting LinkedIn Auto-Poster...
start "LinkedIn Auto-Poster" cmd /k "python scripts/auto_linkedin.py"

echo.
echo All services started!
echo.
echo Odoo: http://localhost:8069
echo Odoo MCP: http://localhost:3000
echo Facebook MCP: http://localhost:3001
echo Twitter MCP: http://localhost:3002
echo.
pause
```

### setup_scheduler.bat
```batch
@echo off
echo Setting up Windows Task Scheduler...
echo.

schtasks /create /tn "AI_Employee_Orchestrator" /tr "python scripts/orchestrator.py" /sc onstart /ru system
schtasks /create /tn "LinkedIn_Engage" /tr "python scripts/linkedin_automation.py engage --likes 5 --comments 2" /sc weekly /d MON,WED,FRI /st 09:00
schtasks /create /tn "CEO_Briefing" /tr "claude -p 'Generate weekly CEO briefing'" /sc weekly /d MON /st 07:00

echo Tasks created!
pause
```

---

## 🔧 Configuration Files

### .env (Main Configuration)
```env
# ===================================
# Core Settings
# ===================================
VAULT_PATH=./AI_Employee_Vault
CHECK_INTERVAL=60
DRY_RUN=true
MAX_ITERATIONS=10
CLAUDE_MODEL=claude-3-5-sonnet-20241022

# ===================================
# Gmail
# ===================================
GMAIL_CREDENTIALS_PATH=./credentials.json

# ===================================
# WhatsApp
# ===================================
WHATSAPP_SESSION_PATH=./whatsapp_session

# ===================================
# LinkedIn
# ===================================
LINKEDIN_SESSION_PATH=./linkedin_session

# ===================================
# Odoo Integration
# ===================================
ODOO_URL=http://localhost:8069
ODOO_DB=odoo
ODOO_USER=admin
ODOO_PASSWORD=admin123
ODOO_MCP_URL=http://localhost:3000

# ===================================
# Facebook & Instagram
# ===================================
FB_ACCESS_TOKEN=your_token_here
FB_PAGE_ID=your_page_id_here
IG_ACCOUNT_ID=your_ig_id_here
FACEBOOK_MCP_PORT=3001

# ===================================
# Twitter/X
# ===================================
TWITTER_API_KEY=your_key_here
TWITTER_API_SECRET=your_secret_here
TWITTER_ACCESS_TOKEN=your_token_here
TWITTER_ACCESS_SECRET=your_secret_here
TWITTER_BEARER_TOKEN=your_bearer_token_here
TWITTER_MCP_PORT=3002

# ===================================
# Approval Workflow
# ===================================
NOTIFICATION_EMAIL=your-email@example.com
APPROVAL_EXPIRY_HOURS=24
```

### mcp.json (MCP Server Configuration)
```json
{
  "mcpServers": {
    "email": {
      "command": "node",
      "args": ["C:\\Spec Kit Plus\\hackathon_00\\gold tier\\scripts\\email-mcp\\index.js"],
      "env": {
        "GMAIL_CREDENTIALS": "./credentials.json"
      }
    },
    "odoo": {
      "command": "node",
      "args": ["C:\\Spec Kit Plus\\hackathon_00\\gold tier\\mcp-odoo-adv\\index.js"],
      "env": {
        "ODOO_URL": "http://localhost:8069",
        "ODOO_DB": "odoo",
        "ODOO_USER": "admin",
        "ODOO_PASSWORD": "admin123"
      }
    },
    "facebook": {
      "command": "node",
      "args": ["C:\\Spec Kit Plus\\hackathon_00\\gold tier\\mcp-facebook\\index.js"],
      "env": {
        "FB_ACCESS_TOKEN": "your_token",
        "FB_PAGE_ID": "your_page_id",
        "IG_ACCOUNT_ID": "your_ig_id"
      }
    },
    "twitter": {
      "command": "node",
      "args": ["C:\\Spec Kit Plus\\hackathon_00\\gold tier\\mcp-twitter\\index.js"],
      "env": {
        "TWITTER_API_KEY": "your_key",
        "TWITTER_API_SECRET": "your_secret",
        "TWITTER_ACCESS_TOKEN": "your_token",
        "TWITTER_ACCESS_SECRET": "your_secret"
      }
    }
  }
}
```

### orchestrator_gold.json
```json
{
  "tier": "gold",
  "components": {
    "gmail_watcher": true,
    "whatsapp_watcher": true,
    "linkedin_automation": true,
    "odoo_integration": true,
    "facebook_instagram": false,
    "twitter_x": false
  },
  "mcp_servers": {
    "email": "scripts/email-mcp/index.js",
    "odoo": "mcp-odoo-adv/index.js"
  },
  "schedules": {
    "linkedin_post": "0 9 * * 1,3,5",
    "odoo_reconciliation": "0 18 * * *",
    "ceo_briefing": "0 7 * * 1"
  }
}
```

---

## 🌐 Service URLs

| Service | URL | Status Check |
|---------|-----|--------------|
| Odoo | http://localhost:8069 | Login page should appear |
| Odoo MCP | http://localhost:3000 | JSON response |
| Facebook MCP | http://localhost:3001 | JSON response |
| Twitter MCP | http://localhost:3002 | JSON response |

---

## 🐛 Troubleshooting

### PostgreSQL Issues
```bash
# Check if running
sc query postgresql-x64-15

# Start service
net start postgresql-x64-15

# Check logs
notepad "C:\Program Files\PostgreSQL\15\data\postgresql.log"
```

### Odoo Issues
```bash
# Check port usage
netstat -ano | findstr :8069

# Kill process
taskkill /PID <PID> /F

# Run with debug
odoo --db-filter=odoo --log-level=debug

# Check logs
notepad "C:\Odoo\odoo.log"
```

### Database Connection Issues
```bash
# Test credentials
"C:\Program Files\PostgreSQL\15\bin\psql.exe" -U odoo -d odoo
# Password: odoo123
```

### LinkedIn Session Issues
```bash
# Delete old session
rmdir /s /q linkedin_session

# Re-run login
$env:DRY_RUN = "false"
python scripts\linkedin_automation.py post --content "Test" --hashtags "Test"
# Login again, then re-enable dry run
```

### MCP Server Issues
```bash
# Check Node.js
node --version

# Reinstall dependencies
cd mcp-odoo-adv
npm install

# Check .env file exists
notepad .env

# Restart server
node index.js
```

---

## 📊 Verification Commands

```bash
# Test PostgreSQL
"C:\Program Files\PostgreSQL\15\bin\psql.exe" -U postgres

# Test Odoo
http://localhost:8069

# Test Odoo MCP
curl http://localhost:3000

# Test Facebook MCP
curl http://localhost:3001

# Test Twitter MCP
curl http://localhost:3002

# Run integration test
python test_odoo_integration.py

# Verify installation
python verify.py
```

---

## 📝 Common Workflows

### Create Invoice via Odoo
1. Open http://localhost:8069
2. Login: admin / admin123
3. Go to Invoicing → Customers → Invoices
4. Click "New"
5. Fill details → Save

### Schedule LinkedIn Post
1. Edit `AI_Employee_Vault/Content/Scheduled_Posts.json`
2. Add post with scheduled time
3. Set status to "approved"
4. Auto-poster will publish at scheduled time

### Cross-Platform Social Media Post
```bash
python scripts/social_poster.py "Your content here"
```

### Process Pending Approvals
1. Check `AI_Employee_Vault/Pending_Approval/`
2. Review each file
3. Move to `Approved/` or `Rejected/`
4. Orchestrator will execute approved actions

---

## 🎯 Daily Operations

### Morning Routine
```bash
# 1. Start all services
start_gold_tier.bat

# 2. Check dashboard
notepad "AI_Employee_Vault\Dashboard.md"

# 3. Review pending approvals
dir "AI_Employee_Vault\Pending_Approval"
```

### Evening Routine
```bash
# 1. Check logs
notepad "AI_Employee_Vault\Logs\%date:~0,10%.json"

# 2. Review LinkedIn activity
notepad "linkedin_session\activity_log.json"

# 3. Stop services (optional)
# Close terminal windows
```

### Weekly Tasks
```bash
# Monday: CEO Briefing
claude -p "Generate weekly CEO briefing for Business_Goals.md"

# Wednesday: LinkedIn Engagement
python scripts\linkedin_automation.py engage --likes 5 --comments 2

# Friday: Social Media Summary
python scripts\social_poster.py --analytics
```

---

## 🔐 Security Best Practices

1. **NEVER commit `.env` file**
   ```bash
   # Verify .gitignore includes .env
   notepad .gitignore
   # Should contain: .env
   ```

2. **Rotate credentials monthly**
   - Change Odoo password
   - Regenerate API tokens
   - Update browser sessions

3. **Use Windows Credential Manager**
   ```bash
   cmdkey /add:OdooDB /user:odoo /pass:odoo123
   ```

4. **Monitor logs daily**
   ```bash
   notepad "AI_Employee_Vault\Logs\%date:~0,10%.json"
   ```

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| `odoo.html` | Complete setup guide (Q&A format) |
| `ODOO_INSTALLATION_GUIDE.md` | Step-by-step Odoo installation |
| `SOCIAL_MEDIA_INTEGRATION_GUIDE.md` | Facebook/Instagram/Twitter setup |
| `README.md` | Project overview |
| `README_SILVER.md` | Silver tier documentation |
| `LINKEDIN_AUTOPOST_SETUP.md` | LinkedIn auto-posting guide |
| `notes.md` | This file - Quick reference |

---

## 🚨 Emergency Procedures

### If Odoo Crashes
```bash
# Restart Odoo
odoo --db-filter=odoo
```

### If PostgreSQL Crashes
```bash
net start postgresql-x64-15
```

### If MCP Server Crashes
```bash
cd mcp-odoo-adv
node index.js
```

### If Everything Fails
```bash
# Restart all services
start_gold_tier.bat
```

---

**Last Updated:** March 26, 2026  
**Version:** 1.0  
**Project:** Gold Tier AI Employee
