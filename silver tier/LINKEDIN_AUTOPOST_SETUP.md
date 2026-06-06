# LinkedIn Auto-Posting Setup Guide

**Safe, Human-in-the-Loop LinkedIn Automation**

---

## 🎯 Overview

This guide explains how LinkedIn auto-posting works in your Silver Tier AI Employee setup.

**Key Safety Features:**
- ✅ **Dry-run mode enabled by default** - No posts will publish until you disable it
- ✅ **Human approval required** - All posts need approval before publishing
- ✅ **Daily limits enforced** - Max 2 posts/day to stay within LinkedIn guidelines
- ✅ **Full audit logging** - All actions logged to `/Logs/`
- ✅ **Content calendar** - Plan and schedule posts in advance

---

## 📁 Files Created

| File | Purpose |
|------|---------|
| `scripts/auto_linkedin.py` | Main auto-posting script |
| `AI_Employee_Vault/Content/Scheduled_Posts.json` | Scheduled posts database |
| `AI_Employee_Vault/Content/LinkedIn_Calendar.md` | Content planning template |
| `AI_Employee_Vault/Needs_Action/LINKEDIN_Post_*.md` | Post requests |

---

## 🔄 How It Works

### Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│ METHOD 1: Scheduled Posts (JSON)                            │
│ Content/Scheduled_Posts.json                                │
│ - Pre-approved posts with scheduled times                   │
│ - Auto-poster checks every 60 seconds                       │
│ - Posts automatically at scheduled time                     │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ METHOD 2: Approval-Based (Markdown Files)                   │
│ Needs_Action/LINKEDIN_Post_*.md                             │
│ - Create post request file                                  │
│ - Orchestrator detects → Creates Plan.md                    │
│ - Claude reviews → Creates approval request                 │
│ - Human moves to /Approved/                                 │
│ - Auto-poster detects → Publishes                           │
└─────────────────────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ AUTO_LINKEDIN.PY (Running continuously)                     │
│ - Checks every 60 seconds                                   │
│ - Detects approved/scheduled posts                          │
│ - Executes: python linkedin_automation.py post ...          │
│ - Logs action to /Logs/                                     │
│ - Moves file to /Done/                                      │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Step 1: Review Created Files

```bash
# Open and review Scheduled_Posts.json
notepad "AI_Employee_Vault\Content\Scheduled_Posts.json"

# Review the sample post request
notepad "AI_Employee_Vault\Needs_Action\LINKEDIN_Post_SilverTier_Announcement.md"
```

### Step 2: Start Auto-Poster (5th Terminal)

**Important:** Dry-run mode is ON by default!

```bash
# Terminal 5: Start LinkedIn Auto-Poster
cd "C:\Spec Kit Plus\hackathon_00\silver tier"
python scripts\auto_linkedin.py
```

You'll see:
```
LinkedIn Auto-Poster initialized
Vault: C:\...\AI_Employee_Vault
Dry run: True  ← SAFE MODE!
Check interval: 60s
DRY RUN MODE - No posts will be published
```

### Step 3: Test with Sample Post

The sample post file is already in `Needs_Action/`. Watch the flow:

1. **Orchestrator** detects the file (within 30 seconds)
2. **Orchestrator** creates `PLAN_linkedin_post_*.md` in `/Plans/`
3. **Claude** (if running) will review and create approval request
4. **You** move approval file to `/Approved/`
5. **Auto-poster** detects approval (within 60 seconds)
6. **Auto-poster** executes LinkedIn post (DRY RUN - won't actually post)
7. **Logs** updated in `/Logs/`

### Step 4: Enable Real Posting (When Ready)

**To disable dry-run and post for real:**

**Option A:** Edit `.env` file:
```env
DRY_RUN=false
```

**Option B:** Set environment variable in terminal:
```bash
set DRY_RUN=false
python scripts\auto_linkedin.py
```

---

## 📝 Creating LinkedIn Posts

### Method 1: Scheduled Posts (JSON)

Edit `Content/Scheduled_Posts.json`:

```json
{
  "id": "post_004",
  "content": "Your post content here...",
  "hashtags": ["Hashtag1", "Hashtag2"],
  "scheduled_datetime": "2026-03-26T09:00:00",
  "status": "draft",
  "posted": false
}
```

**Status values:**
- `draft` - Planning stage
- `approved` - Ready to post at scheduled time
- `rejected` - Will not post

**To approve:** Change `"status": "draft"` to `"status": "approved"`

### Method 2: Approval Workflow (Markdown)

Create file in `Needs_Action/`:

```markdown
---
type: linkedin_post
content: "Your post content..."
hashtags: ["Tag1", "Tag2"]
priority: normal
---

## LinkedIn Post Request

[Description]

## To Approve
Move to /Approved/ to post
```

**Workflow:**
1. Create file in `/Needs_Action/`
2. Orchestrator detects → Creates Plan.md
3. Claude reviews → Creates approval request
4. **You** move file to `/Approved/`
5. Auto-poster publishes

---

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `VAULT_PATH` | `./AI_Employee_Vault` | Path to Obsidian vault |
| `LINKEDIN_SESSION_PATH` | `./linkedin_session` | Browser session storage |
| `DRY_RUN` | `true` | Safe mode (no real posts) |
| `CHECK_INTERVAL` | `60` | Seconds between checks |

### Daily Limits

| Action | Limit |
|--------|-------|
| Posts | 2/day |
| Likes | 50/day |
| Comments | 20/day |
| Connections | 20/day |

Limits are tracked in `linkedin_session/activity_log.json`

---

## 🔍 Monitoring

### Check Logs

```bash
# Today's logs
notepad "AI_Employee_Vault\Logs\2026-03-25.json"

# Auto-poster logs
notepad "auto_linkedin.log"
```

### Check Activity

```bash
# LinkedIn activity log
notepad "linkedin_session\activity_log.json"
```

### Check Scheduled Posts

```bash
# View scheduled posts
notepad "AI_Employee_Vault\Content\Scheduled_Posts.json"
```

---

## 🛑 Stopping Auto-Poster

**To stop the auto-poster:**

```bash
# Press Ctrl+C in the terminal running auto_linkedin.py
```

**To temporarily pause:**
- Set `DRY_RUN=true` in `.env`
- Or don't start the script

**Posts will queue** and wait until auto-poster is running again.

---

## ✅ Safety Checklist

Before enabling real posting:

- [ ] Reviewed all scheduled posts in `Scheduled_Posts.json`
- [ ] Tested with dry-run mode (`DRY_RUN=true`)
- [ ] Verified content is accurate and professional
- [ ] Checked hashtags are relevant (3-5 max)
- [ ] LinkedIn session is active (logged in)
- [ ] Daily limits understood (2 posts/day max)
- [ ] Someone monitoring `/Approved/` folder

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Auto-poster not detecting posts | Check file paths, verify JSON format |
| Post not executing | Check `DRY_RUN` mode, verify LinkedIn session |
| Daily limit reached | Wait 24 hours or reset `activity_log.json` |
| LinkedIn login expired | Run `linkedin_automation.py` manually to re-login |
| Orchestrator not creating Plan.md | Check file type in frontmatter |

---

## 📊 Example: Complete Post Flow

**Scenario:** Post about completing Silver Tier

1. **Create post request:**
   ```
   AI_Employee_Vault/Needs_Action/LINKEDIN_SilverTier.md
   ```

2. **Orchestrator detects** (30 seconds):
   ```
   Found 1 file in Needs_Action
   Processing: LINKEDIN_SilverTier.md
   Created plan: PLAN_linkedin_post_SilverTier_20260325_143022.md
   ```

3. **Claude reviews** (if running):
   - Reads Company Handbook
   - Verifies content guidelines
   - Creates approval request in `/Pending_Approval/`

4. **You approve:**
   ```
   Move: Pending_Approval/APPROVAL_LINKEDIN_SilverTier.md
   To: Approved/
   ```

5. **Auto-poster detects** (60 seconds):
   ```
   Found 1 post ready to publish
   Posting: 🚀 Excited to share...
   Executing: python linkedin_automation.py post ...
   LinkedIn post successful!
   ```

6. **Cleanup:**
   ```
   Move: Approved/LINKEDIN_SilverTier.md
   To: Done/DONE_LINKEDIN_SilverTier.md
   ```

7. **Logged:**
   ```json
   {
     "timestamp": "2026-03-25T14:35:00",
     "action_type": "linkedin_post",
     "status": "success",
     "content_preview": "🚀 Excited to share..."
   }
   ```

---

## 🎯 Best Practices

1. **Always use dry-run for testing**
2. **Review scheduled posts weekly**
3. **Keep content calendar updated**
4. **Monitor logs daily**
5. **Engage with comments within 24 hours**
6. **Track performance metrics**

---

## 📞 Need Help?

1. Check logs in `/Logs/` folder
2. Review `Company_Handbook.md` for guidelines
3. Verify LinkedIn session is active
4. Test with `DRY_RUN=true` first

---

*Last Updated: 2026-03-25*
*Version: 0.1.0*
