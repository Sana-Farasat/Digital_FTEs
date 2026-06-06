# Odoo Community - Complete Installation Guide (Windows)

**Step-by-step guide for Gold Tier AI Employee setup**

---

## 📋 Prerequisites

| Component | Version | Download Link |
|-----------|---------|---------------|
| **Python** | 3.13+ | https://www.python.org/downloads/ |
| **PostgreSQL** | 15 or 16 | https://www.postgresql.org/download/windows/ |
| **Odoo Community** | 19 | https://www.odoo.com/page/download |
| **Node.js** | v24+ LTS | https://nodejs.org/ |

**Estimated Time:** 30-45 minutes

---

## 🗂️ Installation Steps

### **Step 1: Install PostgreSQL**

#### 1.1 Download PostgreSQL

1. Visit: https://www.postgresql.org/download/windows/
2. Click **"Download the installer"**
3. Select **PostgreSQL 15** (recommended)
4. Download the **Windows x86-64** installer

#### 1.2 Run Installer

1. **Run as Administrator**
2. **Installation Directory:**
   ```
   C:\Program Files\PostgreSQL\15
   ```
3. **Select Components:**
   - ✅ PostgreSQL Server
   - ✅ pgAdmin 4
   - ✅ Command Line Tools
   - ❌ Stack Builder (optional)

4. **Password Setup:**
   ```
   Superuser (postgres) password: postgres123
   ```
   ⚠️ **Yeh password yaad rakhna!**

5. **Port:**
   ```
   5432 (default)
   ```

6. **Locale:**
   ```
   Default [English, United States]
   ```

7. **Finish** - Installation complete!

#### 1.3 Verify PostgreSQL

```bash
# Command Prompt run karein
"C:\Program Files\PostgreSQL\15\bin\psql.exe" -U postgres

# Password enter karein: postgres123
# Agar prompt dikhai de to PostgreSQL chal raha hai ✅

\q
# Exit karein
```

---

### **Step 2: Create Odoo Database**

#### 2.1 Open pgAdmin

1. **Start Menu** → Search **"pgAdmin 4"**
2. **Open pgAdmin**
3. **Master Password** set karein (koi bhi password)

#### 2.2 Create Database User

1. **Left Panel:** Servers → PostgreSQL 15 → Login/Group Roles
2. **Right-click** → **Create** → **Login/Group Role**
3. **General Tab:**
   ```
   Name: odoo
   ```
4. **Definition Tab:**
   ```
   Password: odoo123
   ```
5. **Privileges Tab:**
   ```
   Can login? Yes ✅
   Create databases? Yes ✅
   Create roles? Yes ✅
   ```
6. **Save**

#### 2.3 Create Database

1. **Left Panel:** Databases
2. **Right-click** → **Create** → **Database**
3. **General Tab:**
   ```
   Database: odoo
   Owner: odoo
   ```
4. **Save**

#### 2.4 Alternative: Command Line Method

```bash
# Open Command Prompt
"C:\Program Files\PostgreSQL\15\bin\psql.exe" -U postgres

# SQL commands run karein:
CREATE USER odoo WITH PASSWORD 'odoo123';
CREATE DATABASE odoo OWNER odoo;
GRANT ALL PRIVILEGES ON DATABASE odoo TO odoo;
\q
```

---

### **Step 3: Install Odoo Community**

#### **Option A: Official Windows Installer (Recommended)**

##### 3.1 Download Odoo

1. Visit: https://www.odoo.com/page/download
2. Click **"Download"** under **Odoo Community**
3. Select **Windows Installer**
4. Download `.exe` file

##### 3.2 Run Installer

1. **Run as Administrator**
2. **Installation Directory:**
   ```
   C:\Odoo
   ```
3. **PostgreSQL Settings:**
   ```
   Server: localhost
   Port: 5432
   Superuser: postgres
   Password: postgres123
   ```
4. **Odoo Admin Password:**
   ```
   admin123
   ```
   ⚠️ **Yeh password bhi yaad rakhna!**

5. **Install** - Wait for completion
6. **Finish**

##### 3.3 Start Odoo

1. **Start Menu** → Search **"Odoo"**
2. **Click Odoo** - Browser will open automatically
3. **URL:** http://localhost:8069

##### 3.4 First Time Setup

1. **Create Database:**
   ```
   Master Password: admin123
   Database Name: odoo
   Email: your-email@example.com
   Password: admin123
   Language: English
   Country: Pakistan
   ```

2. **Click "Create Database"**

3. **Select Apps (Optional):**
   - ✅ Accounting
   - ✅ Invoicing
   - ✅ Contacts
   - ✅ CRM

4. **Click "Install"**

---

#### **Option B: Python Installation (Advanced)**

##### 3.1 Install Odoo via pip

```bash
# Command Prompt (Admin) run karein
pip install odoo

# Verify installation
odoo --version
```

##### 3.2 Create Odoo Configuration

```bash
# Config file create karein
notepad C:\Odoo\odoo.conf
```

**Paste this content:**
```ini
[options]
; Database settings
db_host = localhost
db_port = 5432
db_user = odoo
db_password = odoo123
db_name = odoo

; Server settings
http_port = 8069
admin_passwd = admin123

; Addons path
addons_path = C:\Odoo\addons

; Logging
log_level = info
logfile = C:\Odoo\odoo.log
```

##### 3.3 Start Odoo

```bash
# Command Prompt run karein
odoo --config C:\Odoo\odoo.conf

# Ya directly:
odoo --db-filter=odoo --addons-path=C:\Odoo\addons
```

---

### **Step 4: Verify Odoo Installation**

#### 4.1 Check Odoo is Running

1. **Browser open karein**
2. **Visit:** http://localhost:8069
3. **Login Page dikhai de** ✅

#### 4.2 Login

```
Database: odoo
Email: your-email@example.com
Password: admin123
```

#### 4.3 Check Services

1. **Apps Menu** → Search **"Accounting"**
2. **Install** if not installed
3. **Verify** all modules working

---

### **Step 5: Install Odoo MCP Server**

#### 5.1 Download MCP Server

```bash
# Gold tier folder mein
cd "C:\Spec Kit Plus\hackathon_00\gold tier"

# Clone MCP repository
git clone https://github.com/AlanOgic/mcp-odoo-adv.git

# Ya manually download karein:
# https://github.com/AlanOgic/mcp-odoo-adv
```

#### 5.2 Install Dependencies

```bash
cd mcp-odoo-adv
npm install
```

#### 5.3 Configure MCP Server

```bash
# Create .env file
notepad .env
```

**Paste this:**
```env
# Odoo Connection
ODOO_URL=http://localhost:8069
ODOO_DB=odoo
ODOO_USER=admin
ODOO_PASSWORD=admin123

# MCP Server
MCP_PORT=3000
MCP_HOST=localhost
```

#### 5.4 Test MCP Server

```bash
# Start MCP server
node index.js

# Should show:
# "Odoo MCP Server running on http://localhost:3000"
```

---

### **Step 6: Configure AI Employee Integration**

#### 6.1 Update .env File

```bash
cd "C:\Spec Kit Plus\hackathon_00\gold tier"
notepad .env
```

**Add these lines:**
```env
# Odoo Integration
ODOO_URL=http://localhost:8069
ODOO_DB=odoo
ODOO_USER=admin
ODOO_PASSWORD=admin123
ODOO_MCP_URL=http://localhost:3000
```

#### 6.2 Update mcp.json

```bash
notepad mcp.json
```

**Add Odoo MCP server:**
```json
{
  "mcpServers": {
    "odoo": {
      "command": "node",
      "args": ["C:\\Spec Kit Plus\\hackathon_00\\gold tier\\mcp-odoo-adv\\index.js"],
      "env": {
        "ODOO_URL": "http://localhost:8069",
        "ODOO_DB": "odoo",
        "ODOO_USER": "admin",
        "ODOO_PASSWORD": "admin123"
      }
    }
  }
}
```

---

## 🔧 Troubleshooting

### **Issue 1: PostgreSQL Not Starting**

```bash
# Check service
sc query postgresql-x64-15

# Start service
net start postgresql-x64-15

# Check logs
notepad "C:\Program Files\PostgreSQL\15\data\postgresql.log"
```

### **Issue 2: Odoo Port Already in Use**

```bash
# Check port usage
netstat -ano | findstr :8069

# Kill process
taskkill /PID <PID> /F

# Ya different port use karein:
odoo --http-port=8070
```

### **Issue 3: Database Connection Failed**

```bash
# Verify credentials
"C:\Program Files\PostgreSQL\15\bin\psql.exe" -U odoo -d odoo

# Password: odoo123
# Agar connect ho jaye to credentials correct hain ✅
```

### **Issue 4: Odoo Not Starting**

```bash
# Check logs
notepad "C:\Odoo\odoo.log"

# Run with debug mode
odoo --db-filter=odoo --log-level=debug
```

---

## 📊 Verification Checklist

| Step | Check | Status |
|------|-------|--------|
| PostgreSQL Installed | `psql --version` | ☐ |
| Database Created | pgAdmin mein dikhai de | ☐ |
| Odoo Installed | `odoo --version` | ☐ |
| Odoo Running | http://localhost:8069 | ☐ |
| MCP Server | http://localhost:3000 | ☐ |
| AI Employee Config | .env updated | ☐ |

---

## 🚀 Quick Start Commands

```bash
# 1. Start PostgreSQL (if not running)
net start postgresql-x64-15

# 2. Start Odoo
odoo --db-filter=odoo

# 3. Start Odoo MCP (separate terminal)
cd "C:\Spec Kit Plus\hackathon_00\gold tier\mcp-odoo-adv"
node index.js

# 4. Start AI Employee (separate terminal)
cd "C:\Spec Kit Plus\hackathon_00\gold tier"
python scripts/orchestrator.py
```

---

## 📝 Important Paths

| Component | Path |
|-----------|------|
| PostgreSQL | `C:\Program Files\PostgreSQL\15\` |
| Odoo | `C:\Odoo\` |
| Odoo Config | `C:\Odoo\odoo.conf` |
| Odoo Logs | `C:\Odoo\odoo.log` |
| MCP Server | `C:\Spec Kit Plus\hackathon_00\gold tier\mcp-odoo-adv\` |
| AI Employee | `C:\Spec Kit Plus\hackathon_00\gold tier\` |

---

## 🎯 Next Steps (After Odoo Installation)

1. ✅ **Odoo Install** - Complete
2. ⏳ **Facebook/Instagram Integration**
3. ⏳ **Twitter/X Integration**
4. ⏳ **Full Integration Testing**
5. ⏳ **Gold Tier Verification**

---

*Last Updated: 2026-03-26*
*Version: 0.1.0*
