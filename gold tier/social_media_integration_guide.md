# Social Media Integration Guide (Gold Tier)

**Facebook, Instagram, and Twitter/X Integration for AI Employee**

---

## 📋 Overview

Gold Tier requires integration with multiple social media platforms for automated posting and analytics.

| Platform | Purpose | API Required |
|----------|---------|--------------|
| Facebook | Page posting, insights | Meta Graph API |
| Instagram | Business account posting | Meta Graph API |
| Twitter/X | Tweet posting, analytics | Twitter API v2 |

**Estimated Time:** 45-60 minutes

---

## 🔵 Part 1: Facebook & Instagram Integration

### **Step 1: Create Meta Developer Account**

#### 1.1 Visit Meta for Developers

```
https://developers.facebook.com/
```

#### 1.2 Create Developer Account

1. **Click:** "Get Started"
2. **Accept Terms**
3. **Complete verification** (may require phone verification)

---

### **Step 2: Create Facebook App**

#### 2.1 Create App

1. **Visit:** https://developers.facebook.com/apps/
2. **Click:** "Create App"
3. **Select Use Case:**
   ```
   ✅ Other → Business
   ```
4. **App Type:**
   ```
   Business
   ```
5. **App Details:**
   ```
   App Name: AI Employee Social
   App Contact Email: your-email@example.com
   ```
6. **Click:** "Create App"

#### 2.2 Add Products

1. **Dashboard → Add Products**
2. **Add:**
   - ✅ Facebook Login
   - ✅ Instagram Graph API
   - ✅ Pages and Groups API

---

### **Step 3: Configure Facebook Login**

#### 3.1 Settings

1. **Left Panel:** Facebook Login → Settings
2. **Valid OAuth Redirect URIs:**
   ```
   http://localhost:3001/auth/facebook/callback
   ```
3. **Save Changes**

#### 3.2 Permissions

**Request these permissions:**
```
pages_manage_posts
pages_read_engagement
pages_manage_metadata
instagram_basic
instagram_content_publish
instagram_manage_comments
```

---

### **Step 4: Get Access Tokens**

#### 4.1 Generate Page Access Token

1. **Visit:** https://developers.facebook.com/tools/explorer/
2. **Select App:** AI Employee Social
3. **Click:** "Generate Access Token"
4. **Select Permissions:**
   ```
   ✅ pages_manage_posts
   ✅ pages_read_engagement
   ```
5. **Copy Token** ⚠️ **Save securely!**

#### 4.2 Get Page ID

1. **Visit your Facebook Page**
2. **URL contains Page ID** or
3. **Use Graph API Explorer:**
   ```
   GET /me/accounts
   ```
4. **Copy Page ID**

---

### **Step 5: Configure Instagram Business Account**

#### 5.1 Link Instagram to Facebook Page

1. **Instagram App → Settings**
2. **Account → Switch to Professional Account**
3. **Connect to Facebook Page** (jo create kiya)

#### 5.2 Get Instagram Account ID

1. **Graph API Explorer:**
   ```
   GET /{page-id}?fields=instagram_business_account
   ```
2. **Copy Instagram Account ID**

---

### **Step 6: Install Facebook/Instagram MCP Server**

#### 6.1 Create MCP Directory

```bash
cd "C:\Spec Kit Plus\hackathon_00\gold tier"
mkdir mcp-facebook
cd mcp-facebook
```

#### 6.2 Initialize Project

```bash
npm init -y
npm install express axios dotenv
```

#### 6.3 Create MCP Server

```bash
notepad index.js
```

**Paste this:**

```javascript
const express = require('express');
const axios = require('axios');
require('dotenv').config();

const app = express();
app.use(express.json());

const PORT = process.env.FACEBOOK_MCP_PORT || 3001;

// Configuration
const FB_ACCESS_TOKEN = process.env.FB_ACCESS_TOKEN;
const FB_PAGE_ID = process.env.FB_PAGE_ID;
const IG_ACCOUNT_ID = process.env.IG_ACCOUNT_ID;
const FB_API_VERSION = 'v19.0';

// Health check
app.get('/', (req, res) => {
  res.json({
    status: 'running',
    service: 'Facebook/Instagram MCP',
    port: PORT
  });
});

// Post to Facebook Page
app.post('/facebook/post', async (req, res) => {
  const { message, link } = req.body;
  
  try {
    const response = await axios.post(
      `https://graph.facebook.com/${FB_API_VERSION}/${FB_PAGE_ID}/feed`,
      {
        message: message,
        access_token: FB_ACCESS_TOKEN,
        ...(link && { link: link })
      }
    );
    
    res.json({ success: true, post_id: response.data.id });
  } catch (error) {
    res.status(500).json({ 
      success: false, 
      error: error.response?.data || error.message 
    });
  }
});

// Post to Instagram
app.post('/instagram/post', async (req, res) => {
  const { caption, image_url } = req.body;
  
  try {
    // Step 1: Create media container
    const containerResponse = await axios.post(
      `https://graph.facebook.com/${FB_API_VERSION}/${IG_ACCOUNT_ID}/media`,
      {
        image_url: image_url,
        caption: caption,
        access_token: FB_ACCESS_TOKEN
      }
    );
    
    const creationId = containerResponse.data.id;
    
    // Step 2: Publish media
    await axios.post(
      `https://graph.facebook.com/${FB_API_VERSION}/${IG_ACCOUNT_ID}/media_publish`,
      {
        creation_id: creationId,
        access_token: FB_ACCESS_TOKEN
      }
    );
    
    res.json({ success: true, message: 'Instagram post published' });
  } catch (error) {
    res.status(500).json({ 
      success: false, 
      error: error.response?.data || error.message 
    });
  }
});

// Get Facebook Page Insights
app.get('/facebook/insights', async (req, res) => {
  try {
    const response = await axios.get(
      `https://graph.facebook.com/${FB_API_VERSION}/${FB_PAGE_ID}/insights`,
      {
        params: {
          metric: 'page_posts_impressions,page_engaged_users',
          access_token: FB_ACCESS_TOKEN
        }
      }
    );
    
    res.json({ success: true, data: response.data });
  } catch (error) {
    res.status(500).json({ 
      success: false, 
      error: error.response?.data || error.message 
    });
  }
});

// Get Instagram Insights
app.get('/instagram/insights', async (req, res) => {
  try {
    const response = await axios.get(
      `https://graph.facebook.com/${FB_API_VERSION}/${IG_ACCOUNT_ID}/insights`,
      {
        params: {
          metric: 'impressions,reach,profile_views',
          access_token: FB_ACCESS_TOKEN
        }
      }
    );
    
    res.json({ success: true, data: response.data });
  } catch (error) {
    res.status(500).json({ 
      success: false, 
      error: error.response?.data || error.message 
    });
  }
});

// Start server
app.listen(PORT, () => {
  console.log(`Facebook/Instagram MCP running on http://localhost:${PORT}`);
});
```

**Save:** `Ctrl + S`

---

### **Step 7: Configure Environment**

```bash
notepad .env
```

**Add these lines:**

```env
# ===================================
# Facebook & Instagram Integration
# ===================================
FB_ACCESS_TOKEN=your_facebook_page_access_token_here
FB_PAGE_ID=your_facebook_page_id_here
IG_ACCOUNT_ID=your_instagram_account_id_here
FACEBOOK_MCP_PORT=3001
```

**Save:** `Ctrl + S`

---

### **Step 8: Test Facebook/Instagram MCP**

```bash
node index.js
```

**Expected:**
```
Facebook/Instagram MCP running on http://localhost:3001
```

**Test in browser:**
```
http://localhost:3001
```

---

## 🐦 Part 2: Twitter/X Integration

### **Step 1: Apply for Twitter Developer Account**

#### 1.1 Visit Twitter Developer Portal

```
https://developer.twitter.com/en/portal/dashboard
```

#### 1.2 Sign Up

1. **Click:** "Sign up for Free Account"
2. **Select Use Case:**
   ```
   Making a bot
   ```
3. **Describe your use case:**
   ```
   AI Employee automation tool for scheduling and posting tweets
   about business updates and industry insights.
   ```
4. **Accept Terms**
5. **Verify email**

**Note:** Approval may take few minutes to few hours.

---

### **Step 2: Create Twitter App**

#### 2.1 Create Project & App

1. **Developer Portal → Projects & Apps**
2. **Click:** "Create App"
3. **App Details:**
   ```
   App Name: AI Employee Twitter
   ```
4. **Permissions:**
   ```
   App permissions: Read and Write
   ```
5. **Create**

#### 2.2 Get Credentials

**Save these securely:**
```
API Key: xxxxxxxxxxxxxxxxxxxxxxxxx
API Key Secret: xxxxxxxxxxxxxxxxxxxxxxxxx
Access Token: xxxxxxxxxxxxxxxxxxxxxxxxx
Access Token Secret: xxxxxxxxxxxxxxxxxxxxxxxxx
Bearer Token: xxxxxxxxxxxxxxxxxxxxxxxxx
```

---

### **Step 3: Install Twitter MCP Server**

#### 3.1 Create MCP Directory

```bash
cd "C:\Spec Kit Plus\hackathon_00\gold tier"
mkdir mcp-twitter
cd mcp-twitter
```

#### 3.2 Initialize Project

```bash
npm init -y
npm install express twitter-api-v2 dotenv
```

#### 3.3 Create MCP Server

```bash
notepad index.js
```

**Paste this:**

```javascript
const express = require('express');
const { TwitterApi } = require('twitter-api-v2');
require('dotenv').config();

const app = express();
app.use(express.json());

const PORT = process.env.TWITTER_MCP_PORT || 3002;

// Initialize Twitter Client
const twitterClient = new TwitterApi({
  appKey: process.env.TWITTER_API_KEY,
  appSecret: process.env.TWITTER_API_SECRET,
  accessToken: process.env.TWITTER_ACCESS_TOKEN,
  accessSecret: process.env.TWITTER_ACCESS_SECRET,
});

const rwClient = twitterClient.readWrite;

// Health check
app.get('/', (req, res) => {
  res.json({
    status: 'running',
    service: 'Twitter/X MCP',
    port: PORT
  });
});

// Post Tweet
app.post('/tweet', async (req, res) => {
  const { text } = req.body;
  
  try {
    const tweet = await rwClient.v2.tweet(text);
    res.json({ success: true, tweet_id: tweet.data.id });
  } catch (error) {
    res.status(500).json({ 
      success: false, 
      error: error.message 
    });
  }
});

// Get User Timeline
app.get('/timeline', async (req, res) => {
  try {
    const { username = 'your_username' } = req.query;
    
    const user = await rwClient.v2.userByUsername(username);
    const tweets = await rwClient.v2.userTimeline(user.data.id, {
      max_results: 10,
      'tweet.fields': ['created_at', 'public_metrics']
    });
    
    res.json({ success: true, tweets: tweets.data.data });
  } catch (error) {
    res.status(500).json({ 
      success: false, 
      error: error.message 
    });
  }
});

// Get Tweet Analytics
app.get('/analytics', async (req, res) => {
  try {
    const { tweet_id } = req.query;
    
    const tweet = await rwClient.v2.singleTweet(tweet_id, {
      'tweet.fields': ['public_metrics']
    });
    
    res.json({ 
      success: true, 
      metrics: tweet.data.public_metrics 
    });
  } catch (error) {
    res.status(500).json({ 
      success: false, 
      error: error.message 
    });
  }
});

// Search Tweets
app.get('/search', async (req, res) => {
  try {
    const { query } = req.query;
    
    const tweets = await rwClient.v2.search(query, {
      max_results: 10,
      'tweet.fields': ['created_at', 'public_metrics']
    });
    
    res.json({ success: true, tweets: tweets.data.data });
  } catch (error) {
    res.status(500).json({ 
      success: false, 
      error: error.message 
    });
  }
});

// Start server
app.listen(PORT, () => {
  console.log(`Twitter/X MCP running on http://localhost:${PORT}`);
});
```

**Save:** `Ctrl + S`

---

### **Step 4: Configure Environment**

```bash
notepad .env
```

**Add these lines:**

```env
# ===================================
# Twitter/X Integration
# ===================================
TWITTER_API_KEY=your_api_key_here
TWITTER_API_SECRET=your_api_secret_here
TWITTER_ACCESS_TOKEN=your_access_token_here
TWITTER_ACCESS_SECRET=your_access_secret_here
TWITTER_BEARER_TOKEN=your_bearer_token_here
TWITTER_MCP_PORT=3002
```

**Save:** `Ctrl + S`

---

### **Step 5: Test Twitter MCP**

```bash
node index.js
```

**Expected:**
```
Twitter/X MCP running on http://localhost:3002
```

**Test in browser:**
```
http://localhost:3002
```

---

## 🔗 Part 3: Update AI Employee Configuration

### **Step 1: Update mcp.json**

```bash
cd "C:\Spec Kit Plus\hackathon_00\gold tier"
notepad mcp.json
```

**Update with all MCP servers:**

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

**Save:** `Ctrl + S`

---

### **Step 2: Update Startup Script**

```bash
notepad start_gold_tier.bat
```

**Update with all services:**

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

**Save:** `Ctrl + S`

---

### **Step 3: Create Social Media Posting Script**

```bash
notepad scripts\social_poster.py
```

**Paste this:**

```python
#!/usr/bin/env python3
"""Cross-platform social media posting for Gold Tier AI Employee"""

import os
import sys
import json
import requests
import logging
from pathlib import Path
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SocialMediaPoster:
    """Post to multiple platforms simultaneously"""
    
    def __init__(self):
        self.facebook_mcp = os.getenv('FACEBOOK_MCP_URL', 'http://localhost:3001')
        self.twitter_mcp = os.getenv('TWITTER_MCP_URL', 'http://localhost:3002')
        self.linkedin_session = os.getenv('LINKEDIN_SESSION_PATH', './linkedin_session')
        self.dry_run = os.getenv('DRY_RUN', 'true').lower() == 'true'
    
    def post_to_all(self, content: str, platforms: list = None) -> dict:
        """Post content to all configured platforms"""
        if platforms is None:
            platforms = ['facebook', 'twitter', 'linkedin']
        
        results = {}
        
        if self.dry_run:
            logger.info(f"[DRY RUN] Would post to {platforms}:")
            logger.info(f"Content: {content[:100]}...")
            return {'dry_run': True, 'platforms': platforms}
        
        # Post to Facebook
        if 'facebook' in platforms:
            results['facebook'] = self.post_facebook(content)
        
        # Post to Twitter
        if 'twitter' in platforms:
            results['twitter'] = self.post_twitter(content)
        
        # Post to LinkedIn (use existing automation)
        if 'linkedin' in platforms:
            results['linkedin'] = self.post_linkedin(content)
        
        return results
    
    def post_facebook(self, content: str) -> dict:
        """Post to Facebook Page"""
        try:
            response = requests.post(
                f"{self.facebook_mcp}/facebook/post",
                json={'message': content},
                timeout=30
            )
            return response.json()
        except Exception as e:
            logger.error(f"Facebook post failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def post_twitter(self, content: str) -> dict:
        """Post to Twitter/X"""
        try:
            response = requests.post(
                f"{self.twitter_mcp}/tweet",
                json={'text': content},
                timeout=30
            )
            return response.json()
        except Exception as e:
            logger.error(f"Twitter post failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def post_linkedin(self, content: str) -> dict:
        """Post to LinkedIn using existing automation"""
        try:
            import subprocess
            result = subprocess.run(
                [sys.executable, 'scripts/linkedin_automation.py', 'post',
                 '--content', content, '--session-path', self.linkedin_session],
                capture_output=True, text=True, timeout=300
            )
            return {'success': result.returncode == 0, 'output': result.stdout}
        except Exception as e:
            logger.error(f"LinkedIn post failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_analytics_summary(self) -> dict:
        """Get analytics from all platforms"""
        summary = {}
        
        # Facebook Insights
        try:
            response = requests.get(f"{self.facebook_mcp}/facebook/insights", timeout=10)
            summary['facebook'] = response.json()
        except Exception as e:
            summary['facebook'] = {'error': str(e)}
        
        # Twitter Analytics
        try:
            response = requests.get(f"{self.twitter_mcp}/timeline", timeout=10)
            summary['twitter'] = response.json()
        except Exception as e:
            summary['twitter'] = {'error': str(e)}
        
        return summary


def main():
    """Main entry point"""
    poster = SocialMediaPoster()
    
    if len(sys.argv) < 2:
        print("Usage: python social_poster.py 'Your post content here'")
        sys.exit(1)
    
    content = ' '.join(sys.argv[1:])
    results = poster.post_to_all(content)
    
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
```

**Save:** `Ctrl + S`

---

## ✅ Part 4: Final Verification

### **Test All MCP Servers**

```bash
# Test Facebook MCP
curl http://localhost:3001

# Test Twitter MCP
curl http://localhost:3002

# Test Odoo MCP
curl http://localhost:3000
```

**All should return JSON status** ✅

---

### **Test Cross-Platform Posting**

```bash
cd "C:\Spec Kit Plus\hackathon_00\gold tier"
python scripts/social_poster.py "Test post from AI Employee Gold Tier"
```

---

## 📊 Gold Tier Complete Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    AI EMPLOYEE (Gold Tier)                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Watchers:                                                  │
│  ├─ Gmail Watcher                                           │
│  ├─ WhatsApp Watcher                                        │
│  └─ LinkedIn Automation                                     │
│                                                             │
│  MCP Servers:                                               │
│  ├─ Email MCP (Port: varies)                                │
│  ├─ Odoo MCP (Port: 3000)                                   │
│  ├─ Facebook/Instagram MCP (Port: 3001)                     │
│  └─ Twitter/X MCP (Port: 3002)                              │
│                                                             │
│  Integrations:                                              │
│  ├─ Odoo Community (Accounting/Invoicing)                   │
│  ├─ Facebook Page (Business posting)                        │
│  ├─ Instagram (Business account)                            │
│  └─ Twitter/X (Tweet posting)                               │
│                                                             │
│  Orchestrator:                                              │
│  └─ Coordinates all watchers and MCP servers                │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start Commands

```bash
# Start all services
start_gold_tier.bat

# Post to all platforms
python scripts/social_poster.py "Your content here"

# Get analytics
python scripts/social_poster.py --analytics

# Stop all services
# Close all terminal windows
```

---

## 📝 Important URLs

| Service | URL |
|---------|-----|
| Odoo | http://localhost:8069 |
| Odoo MCP | http://localhost:3000 |
| Facebook MCP | http://localhost:3001 |
| Twitter MCP | http://localhost:3002 |

---

## 🔐 Security Notes

1. **NEVER commit `.env` file** to version control
2. **Rotate access tokens** monthly
3. **Use environment variables** for all credentials
4. **Monitor API usage** to stay within rate limits
5. **Review posts** before publishing (use DRY_RUN mode)

---

*Last Updated: 2026-03-26*
*Version: 0.1.0*
