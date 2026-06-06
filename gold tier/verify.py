#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Silver Tier Verification Script

Checks that all Silver Tier components are properly installed and configured.

Usage:
    python verify.py
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from datetime import datetime

# Colors for output
class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'=' * 60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text:^60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'=' * 60}{Colors.END}\n")

def print_check(name, status, message=""):
    status_icon = {
        'pass': f"{Colors.GREEN}✓{Colors.END}",
        'warn': f"{Colors.YELLOW}⚠{Colors.END}",
        'fail': f"{Colors.RED}✗{Colors.END}",
        'info': f"{Colors.BLUE}ℹ{Colors.END}"
    }
    
    icon = status_icon.get(status, ' ')
    print(f"{icon} {name:<40} {message}")

def check_python_version():
    """Check Python version."""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print_check(f"Python version ({version.major}.{version.minor}.{version.micro})", 'pass')
        return True
    else:
        print_check(f"Python version ({version.major}.{version.minor}.{version.micro})", 'fail', 'Need 3.10+')
        return False

def check_dependencies():
    """Check required Python dependencies."""
    print_header("Checking Python Dependencies")
    
    deps = {
        'google-api-python-client': 'Gmail API',
        'google-auth': 'Google Auth',
        'google-auth-oauthlib': 'Google OAuth',
        'google-auth-httplib2': 'Google HTTP',
        'playwright': 'Browser Automation',
        'watchdog': 'File System Watching',
        'python-dotenv': 'Environment Variables',
        'requests': 'HTTP Requests'
    }
    
    all_installed = True
    for package, purpose in deps.items():
        try:
            __import__(package.replace('-', '_'))
            print_check(f"{package} ({purpose})", 'pass')
        except ImportError:
            print_check(f"{package} ({purpose})", 'fail', 'Not installed')
            all_installed = False
    
    return all_installed

def check_playwright_browsers():
    """Check if Playwright browsers are installed."""
    print_header("Checking Playwright Browsers")
    
    try:
        result = subprocess.run(
            ['playwright', 'install', '--dry-run'],
            capture_output=True,
            text=True,
            timeout=30
        )
        if 'already installed' in result.stdout.lower() or result.returncode == 0:
            print_check("Playwright browsers", 'pass')
            return True
        else:
            print_check("Playwright browsers", 'warn', 'Run: playwright install')
            return False
    except:
        print_check("Playwright browsers", 'warn', 'Run: playwright install')
        return False

def check_node_npm():
    """Check Node.js and npm."""
    print_header("Checking Node.js/npm")
    
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        print_check(f"Node.js ({result.stdout.strip()})", 'pass')
    except:
        print_check("Node.js", 'fail', 'Not found')
        return False
    
    try:
        result = subprocess.run(['npm', '--version'], capture_output=True, text=True)
        print_check(f"npm ({result.stdout.strip()})", 'pass')
    except:
        print_check("npm", 'warn', 'Not found')
    
    return True

def check_email_mcp():
    """Check Email MCP server setup."""
    print_header("Checking Email MCP Server")
    
    mcp_path = Path('scripts/email-mcp')
    
    if not mcp_path.exists():
        print_check("Email MCP directory", 'fail', 'Not found')
        return False
    
    print_check("Email MCP directory", 'pass')
    
    # Check package.json
    if (mcp_path / 'package.json').exists():
        print_check("package.json", 'pass')
    else:
        print_check("package.json", 'fail', 'Not found')
        return False
    
    # Check index.js
    if (mcp_path / 'index.js').exists():
        print_check("index.js", 'pass')
    else:
        print_check("index.js", 'fail', 'Not found')
        return False
    
    # Check authenticate.js
    if (mcp_path / 'authenticate.js').exists():
        print_check("authenticate.js", 'pass')
    else:
        print_check("authenticate.js", 'fail', 'Not found')
        return False
    
    # Check node_modules
    if (mcp_path / 'node_modules').exists():
        print_check("npm dependencies", 'pass')
    else:
        print_check("npm dependencies", 'warn', 'Run: cd scripts/email-mcp && npm install')
    
    # Check credentials
    if (mcp_path.parent / 'credentials.json').exists():
        print_check("credentials.json", 'pass')
        
        # Check token
        if (mcp_path.parent / 'token.json').exists():
            print_check("token.json (OAuth)", 'pass')
        else:
            print_check("token.json (OAuth)", 'warn', 'Run: node scripts/email-mcp/authenticate.js')
    else:
        print_check("credentials.json", 'warn', 'Download from Google Cloud Console')
    
    return True

def check_vault_structure():
    """Check Obsidian vault structure."""
    print_header("Checking Obsidian Vault Structure")
    
    vault_path = Path('AI_Employee_Vault')
    
    if not vault_path.exists():
        print_check("Vault directory", 'fail', 'Not found')
        return False
    
    print_check("Vault directory", 'pass')
    
    # Required folders
    required_folders = [
        'Inbox',
        'Needs_Action',
        'Plans',
        'Pending_Approval',
        'Approved',
        'Rejected',
        'Done',
        'Logs',
        'Accounting',
        'Briefings'
    ]
    
    all_exist = True
    for folder in required_folders:
        if (vault_path / folder).exists():
            print_check(f"/{folder}", 'pass')
        else:
            print_check(f"/{folder}", 'warn', 'Will create on first run')
            all_exist = False
    
    # Required files
    required_files = ['Dashboard.md', 'Company_Handbook.md', 'Business_Goals.md']
    
    for file in required_files:
        if (vault_path / file).exists():
            print_check(f"{file}", 'pass')
        else:
            print_check(f"{file}", 'fail', 'Not found')
            all_exist = False
    
    # Check Plan template
    if (vault_path / 'Plans' / 'Plan_Template.md').exists():
        print_check("Plans/Plan_Template.md", 'pass')
    else:
        print_check("Plans/Plan_Template.md", 'warn', 'Will create on first run')
    
    return all_exist

def check_scripts():
    """Check Python scripts."""
    print_header("Checking Automation Scripts")
    
    scripts = [
        'scripts/base_watcher.py',
        'scripts/gmail_watcher.py',
        'scripts/whatsapp_watcher.py',
        'scripts/linkedin_automation.py',
        'scripts/orchestrator.py',
        'scripts/approval_handler.py',
        'scripts/ralph_wiggum.py'
    ]
    
    all_exist = True
    for script in scripts:
        if Path(script).exists():
            print_check(script, 'pass')
        else:
            print_check(script, 'fail', 'Not found')
            all_exist = False
    
    return all_exist

def check_skills():
    """Check Qwen skills."""
    print_header("Checking Qwen Skills")
    
    skills_path = Path('.qwen/skills')
    
    if not skills_path.exists():
        print_check("Skills directory", 'fail', 'Not found')
        return False
    
    print_check("Skills directory", 'pass')
    
    # Required skills
    required_skills = [
        '.qwen/skills/ai-employee-core/SKILL.md',
        '.qwen/skills/browsing-with-playwright/SKILL.md',
        '.qwen/skills/linkedin-automation/SKILL.md'
    ]
    
    all_exist = True
    for skill in required_skills:
        if Path(skill).exists():
            print_check(skill, 'pass')
        else:
            print_check(skill, 'fail', 'Not found')
            all_exist = False
    
    return all_exist

def check_environment():
    """Check environment configuration."""
    print_header("Checking Environment Configuration")
    
    if Path('.env').exists():
        print_check(".env file", 'pass')
        
        # Check for required variables
        with open('.env', 'r', encoding='utf-8') as f:
            content = f.read()
        
        required_vars = ['VAULT_PATH', 'GMAIL_CREDENTIALS_PATH']
        for var in required_vars:
            if var in content:
                print_check(f"{var} configured", 'pass')
            else:
                print_check(f"{var}", 'warn', 'Not set in .env')
    else:
        print_check(".env file", 'warn', 'Copy from .env.example')
    
    return True

def check_mcp_config():
    """Check MCP configuration."""
    print_header("Checking MCP Configuration")
    
    if Path('mcp.json').exists():
        print_check("mcp.json", 'pass')
        
        try:
            with open('mcp.json', 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            if 'servers' in config:
                print_check(f"MCP servers configured ({len(config['servers'])})", 'pass')
                for server in config['servers']:
                    print_check(f"  - {server.get('name', 'unknown')}", 'info')
            else:
                print_check("MCP servers", 'warn', 'No servers configured')
        except:
            print_check("mcp.json parsing", 'fail', 'Invalid JSON')
            return False
    else:
        print_check("mcp.json", 'warn', 'Not found')
    
    return True

def print_summary(results):
    """Print summary of checks."""
    print_header("Summary")
    
    total = len(results)
    passed = sum(1 for r in results if r)
    failed = total - passed
    
    print(f"Total Checks: {total}")
    print(f"{Colors.GREEN}Passed: {passed}{Colors.END}")
    if failed > 0:
        print(f"{Colors.RED}Failed/Warnings: {failed}{Colors.END}")
    
    print()
    
    if failed == 0:
        print(f"{Colors.GREEN}{Colors.BOLD}✓ All checks passed! Silver Tier is ready.{Colors.END}")
        print("\nNext steps:")
        print("1. Set up Gmail API credentials (if not done)")
        print("2. Run: node scripts/email-mcp/authenticate.js")
        print("3. Start watchers: python scripts/gmail_watcher.py")
        print("4. Start orchestrator: python scripts/orchestrator.py")
        print("5. Configure Task Scheduler: setup_scheduler.bat")
    else:
        print(f"{Colors.YELLOW}{Colors.BOLD}⚠ Some checks failed. Please review and fix issues above.{Colors.END}")
        print("\nRefer to README_SILVER.md for setup instructions.")

def main():
    """Main verification function."""
    print_header("AI Employee - Silver Tier Verification")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Working Directory: {Path.cwd()}")
    
    results = []
    
    # Run all checks
    results.append(check_python_version())
    results.append(check_dependencies())
    results.append(check_playwright_browsers())
    results.append(check_node_npm())
    results.append(check_email_mcp())
    results.append(check_vault_structure())
    results.append(check_scripts())
    results.append(check_skills())
    results.append(check_environment())
    results.append(check_mcp_config())
    
    # Print summary
    print_summary(results)
    
    # Return exit code
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
