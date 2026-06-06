#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CEO Briefing Generator

Automatically generates weekly business summaries by pulling data from Odoo.
Creates comprehensive reports including:
- Revenue and invoice status
- Pending tasks and bottlenecks
- Social media performance
- Action items for the week

Usage:
    python ceo_briefing.py [--force] [--output PATH]

Options:
    --force    Force regenerate even if already run this week
    --output   Output path for briefing (default: ../AI_Employee_Vault/Briefings/)
"""

import os
import sys
import json
import argparse
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import xmlrpc.client

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class OdooClient:
    """Simple Odoo XML-RPC client."""
    
    def __init__(self, url: str, db: str, user: str, password: str):
        self.url = url
        self.db = db
        self.user = user
        self.password = password
        self.uid = None
        self.models = None
        self.common = None
    
    def connect(self) -> bool:
        """Connect to Odoo."""
        try:
            self.common = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/common')
            self.uid = self.common.authenticate(self.db, self.user, self.password, {})
            self.models = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/object')
            logger.info(f"Connected to Odoo: {self.url}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Odoo: {e}")
            return False
    
    def search_read(self, model: str, domain: List, fields: List[str]) -> List[Dict]:
        """Search and read records."""
        try:
            return self.models.execute_kw(
                self.db, self.uid, self.password,
                model, 'search_read',
                [domain, {'fields': fields}]
            )
        except Exception as e:
            logger.warning(f"Error reading {model}: {e}")
            return []
    
    def get_invoices(self, days: int = 7) -> Dict:
        """Get invoice statistics."""
        since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')
        
        invoices = self.search_read(
            'account.move',
            [['invoice_date', '>=', since]],
            ['invoice_date', 'name', 'partner_id', 'amount_total', 'state', 'move_type']
        )
        
        total_invoiced = sum(inv.get('amount_total', 0) for inv in invoices)
        paid = sum(inv.get('amount_total', 0) for inv in invoices if inv.get('state') == 'posted')
        
        return {
            'count': len(invoices),
            'total': total_invoiced,
            'paid': paid,
            'pending': total_invoiced - paid,
            'invoices': invoices[:10]
        }
    
    def get_sales_orders(self, days: int = 7) -> Dict:
        """Get sales order statistics."""
        since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')
        
        orders = self.search_read(
            'sale.order',
            [['date_order', '>=', since]],
            ['date_order', 'name', 'partner_id', 'amount_total', 'state']
        )
        
        total = sum(order.get('amount_total', 0) for order in orders)
        
        return {
            'count': len(orders),
            'total': total,
            'confirmed': sum(1 for o in orders if o.get('state') in ['sale', 'done']),
            'orders': orders[:10]
        }
    
    def get_tasks(self) -> Dict:
        """Get project task statistics."""
        tasks = self.search_read(
            'project.task',
            [],
            ['name', 'stage_id', 'priority', 'partner_id', 'user_ids']
        )
        
        return {
            'total': len(tasks),
            'todo': sum(1 for t in tasks if t.get('stage_id') and 'todo' in str(t.get('stage_id')).lower()),
            'in_progress': sum(1 for t in tasks if t.get('stage_id') and 'progress' in str(t.get('stage_id')).lower()),
            'done': sum(1 for t in tasks if t.get('stage_id') and 'done' in str(t.get('stage_id')).lower()),
        }
    
    def get_partners(self, days: int = 30) -> Dict:
        """Get new customer statistics."""
        since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')
        
        partners = self.search_read(
            'res.partner',
            [['create_date', '>=', since], ['customer_rank', '>', 0]],
            ['name', 'create_date', 'email']
        )
        
        return {
            'new_customers_30d': len(partners),
            'customers': partners[:10]
        }


class CEOBriefingGenerator:
    """Generate weekly CEO briefings."""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path).resolve()
        self.briefings_dir = self.vault_path / 'Briefings'
        self.briefings_dir.mkdir(parents=True, exist_ok=True)
        
        # Odoo config from environment
        self.odoo_url = os.getenv('ODOO_URL', 'http://localhost:8069')
        self.odoo_db = os.getenv('ODOO_DB', 'odoo')
        self.odoo_user = os.getenv('ODOO_USER', 'admin')
        self.odoo_password = os.getenv('ODOO_PASSWORD', 'admin123')
        
        self.odoo_client = None
    
    def connect_odoo(self) -> bool:
        """Connect to Odoo."""
        self.odoo_client = OdooClient(
            self.odoo_url, self.odoo_db, 
            self.odoo_user, self.odoo_password
        )
        return self.odoo_client.connect()
    
    def check_already_run_this_week(self) -> bool:
        """Check if briefing already generated this week."""
        today = datetime.now()
        week_start = today - timedelta(days=today.weekday())
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
        
        for f in self.briefings_dir.glob('CEO_Briefing_*.md'):
            try:
                mtime = datetime.fromtimestamp(f.stat().st_mtime)
                if mtime >= week_start:
                    logger.info(f"Briefing already exists for this week: {f.name}")
                    return True
            except Exception:
                pass
        return False
    
    def generate_briefing(self, force: bool = False) -> Optional[Path]:
        """Generate the CEO briefing."""
        if not force and self.check_already_run_this_week():
            logger.info("Skipping - briefing already generated this week")
            return None
        
        # Connect to Odoo
        if not self.connect_odoo():
            logger.warning("Could not connect to Odoo - generating partial briefing")
            return self._generate_partial_briefing()
        
        # Gather data
        logger.info("Gathering data from Odoo...")
        invoices_7d = self.odoo_client.get_invoices(7)
        invoices_30d = self.odoo_client.get_invoices(30)
        sales_7d = self.odoo_client.get_sales_orders(7)
        sales_30d = self.odoo_client.get_sales_orders(30)
        tasks = self.odoo_client.get_tasks()
        partners = self.odoo_client.get_partners(30)
        
        # Generate markdown
        today = datetime.now()
        filename = f"CEO_Briefing_{today.strftime('%Y-%m-%d')}.md"
        output_path = self.briefings_dir / filename
        
        content = self._generate_markdown(
            today, invoices_7d, invoices_30d, sales_7d, 
            sales_30d, tasks, partners
        )
        
        output_path.write_text(content, encoding='utf-8')
        logger.info(f"Briefing generated: {output_path}")
        
        # Also update Dashboard with summary
        self._update_dashboard_summary(invoices_7d, sales_7d, tasks)
        
        return output_path
    
    def _generate_partial_briefing(self) -> Optional[Path]:
        """Generate briefing without Odoo data."""
        today = datetime.now()
        filename = f"CEO_Briefing_{today.strftime('%Y-%m-%d')}.md"
        output_path = self.briefings_dir / filename
        
        content = f"""# CEO Briefing - {today.strftime('%B %d, %Y')}

> ⚠️ **Note**: Could not connect to Odoo. Some metrics unavailable.

## Summary

- Date: {today.strftime('%Y-%m-%d')}
- Status: Partial Data

## Action Items

- [ ] Verify Odoo connection
- [ ] Review pending approvals

---
*Generated by AI Employee*
"""
        
        output_path.write_text(content, encoding='utf-8')
        return output_path
    
    def _generate_markdown(self, today: datetime, 
                           inv_7d: Dict, inv_30d: Dict,
                           sales_7d: Dict, sales_30d: Dict,
                           tasks: Dict, partners: Dict) -> str:
        """Generate markdown briefing."""
        
        return f"""# CEO Briefing - {today.strftime('%B %d, %Y')}

## Executive Summary

| Metric | This Week | Last 30 Days |
|--------|-----------|--------------|
| Revenue (Invoiced) | ${inv_7d['total']:,.2f} | ${inv_30d['total']:,.2f} |
| Revenue (Collected) | ${inv_7d['paid']:,.2f} | - |
| Pending Payment | ${inv_7d['pending']:,.2f} | ${inv_30d['pending']:,.2f} |
| New Sales Orders | {sales_7d['count']} | {sales_30d['count']} |
| New Customers | - | {partners['new_customers_30d']} |

## Revenue Analysis

### This Week (Last 7 Days)
- **Invoiced**: ${inv_7d['total']:,.2f} ({inv_7d['count']} invoices)
- **Collected**: ${inv_7d['paid']:,.2f}
- **Outstanding**: ${inv_7d['pending']:,.2f}

### This Month (Last 30 Days)
- **Invoiced**: ${inv_30d['total']:,.2f} ({inv_30d['count']} invoices)
- **Outstanding**: ${inv_30d['pending']:,.2f}

## Sales Pipeline

### This Week
- **New Orders**: {sales_7d['count']} orders worth ${sales_7d['total']:,.2f}
- **Confirmed**: {sales_7d['confirmed']} orders

### This Month
- **New Orders**: {sales_30d['count']} orders worth ${sales_30d['total']:,.2f}

## Project Tasks

| Status | Count |
|--------|-------|
| To Do | {tasks.get('todo', 0)} |
| In Progress | {tasks.get('in_progress', 0)} |
| Done | {tasks.get('done', 0)} |
| **Total** | {tasks.get('total', 0)} |

## Customer Growth

- **New Customers (30d)**: {partners['new_customers_30d']}

## Action Items

- [ ] Review overdue invoices
- [ ] Check high-priority tasks
- [ ] Follow up on pending sales orders

## Notes

_Generated automatically by AI Employee via Odoo integration._

---
*Last updated: {today.strftime('%Y-%m-%d %H:%M:%S')}*
"""
    
    def _update_dashboard_summary(self, invoices: Dict, sales: Dict, tasks: Dict):
        """Update Dashboard.md with quick summary."""
        dashboard_path = self.vault_path / 'Dashboard.md'
        if not dashboard_path.exists():
            return
        
        try:
            content = dashboard_path.read_text(encoding='utf-8')
            
            # Find and replace summary section
            summary_marker = "<!-- CEO_BRIEFING_SUMMARY -->"
            if summary_marker in content:
                # Replace existing summary
                new_summary = self._get_dashboard_snippet(invoices, sales, tasks)
                start = content.find(summary_marker) + len(summary_marker)
                end = content.find("<!-- /CEO_BRIEFING_SUMMARY -->")
                if end > start:
                    content = content[:start] + "\n" + new_summary + "\n" + content[end + len("<!-- /CEO_BRIEFING_SUMMARY -->"):]
            else:
                # Add new summary at end
                new_summary = f"\n{summary_marker}\n{self._get_dashboard_snippet(invoices, sales, tasks)}\n<!-- /CEO_BRIEFING_SUMMARY -->\n"
                content += new_summary
            
            dashboard_path.write_text(content, encoding='utf-8')
            logger.info("Dashboard updated with briefing summary")
        except Exception as e:
            logger.warning(f"Could not update dashboard: {e}")
    
    def _get_dashboard_snippet(self, invoices: Dict, sales: Dict, tasks: Dict) -> str:
        """Get snippet for dashboard."""
        return f"""
### This Week's Performance
- 💰 Invoiced: **${invoices['total']:,.2f}**
- 📦 Orders: **{sales['count']}** (${sales['total']:,.2f})
- ✅ Tasks Done: **{tasks.get('done', 0)}**
"""


def main():
    parser = argparse.ArgumentParser(description='Generate Weekly CEO Briefing')
    parser.add_argument('--force', action='store_true', help='Force regenerate')
    parser.add_argument('--output', default='../AI_Employee_Vault/Briefings', 
                        help='Output directory')
    args = parser.parse_args()
    
    vault_path = os.getenv('VAULT_PATH', '../AI_Employee_Vault')
    generator = CEOBriefingGenerator(vault_path)
    
    result = generator.generate_briefing(force=args.force)
    if result:
        print(f"Briefing generated: {result}")
    else:
        print("No briefing generated (already exists for this week)")


if __name__ == '__main__':
    main()
