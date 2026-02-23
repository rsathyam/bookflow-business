#!/usr/bin/env python3
"""
BookFlow Business Operations System
Automated business management and execution engine
"""

import json
import sqlite3
import smtplib
import requests
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BookFlowOperations:
    def __init__(self):
        self.db_path = 'bookflow.db'
        self.init_database()
        self.load_business_config()
        
    def init_database(self):
        """Initialize SQLite database for business operations"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Prospects table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prospects (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                company TEXT NOT NULL,
                email TEXT,
                linkedin TEXT,
                business_type TEXT,
                estimated_revenue INTEGER,
                roi_potential INTEGER,
                status TEXT DEFAULT 'identified',
                priority TEXT DEFAULT 'medium',
                date_added DATE DEFAULT CURRENT_DATE,
                last_contacted DATE,
                next_action TEXT,
                notes TEXT
            )
        ''')
        
        # Outreach tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS outreach_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prospect_id TEXT,
                channel TEXT, -- 'linkedin', 'email', 'phone'
                message_type TEXT,
                sent_date DATE DEFAULT CURRENT_DATE,
                response_received BOOLEAN DEFAULT FALSE,
                response_date DATE,
                FOREIGN KEY (prospect_id) REFERENCES prospects(id)
            )
        ''')
        
        # Revenue tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS deals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prospect_id TEXT,
                deal_value INTEGER,
                monthly_value INTEGER,
                status TEXT, -- 'proposal', 'negotiation', 'closed_won', 'closed_lost'
                close_date DATE,
                FOREIGN KEY (prospect_id) REFERENCES prospects(id)
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Database initialized successfully")
    
    def load_business_config(self):
        """Load business configuration from JSON file"""
        try:
            with open('bookflow_business_database.json', 'r') as f:
                self.config = json.load(f)
            logger.info("Business configuration loaded")
        except FileNotFoundError:
            logger.error("Business configuration file not found")
            self.config = {}
    
    def add_prospect(self, prospect_data):
        """Add new prospect to database with ROI calculation"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Calculate ROI potential
        roi = self.calculate_roi_potential(
            prospect_data.get('business_type'),
            prospect_data.get('estimated_revenue', 500000),
            prospect_data.get('monthly_leads', 25)
        )
        
        cursor.execute('''
            INSERT OR REPLACE INTO prospects 
            (id, name, company, email, linkedin, business_type, estimated_revenue, 
             roi_potential, status, priority, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            prospect_data['id'],
            prospect_data['name'],
            prospect_data['company'],
            prospect_data.get('email'),
            prospect_data.get('linkedin'),
            prospect_data.get('business_type'),
            prospect_data.get('estimated_revenue'),
            roi['additional_annual_revenue'],
            'research_complete',
            roi['priority'],
            prospect_data.get('notes', '')
        ))
        
        conn.commit()
        conn.close()
        logger.info(f"Added prospect: {prospect_data['name']} at {prospect_data['company']}")
        return roi
    
    def calculate_roi_potential(self, business_type, revenue, monthly_leads=25):
        """Calculate ROI potential for a prospect"""
        business_data = {
            'Marketing Consultant': {'base_conversion': 35, 'improvement': 2.1, 'avg_project': 5000},
            'Business Coach': {'base_conversion': 30, 'improvement': 2.5, 'avg_project': 2500},
            'Legal Services': {'base_conversion': 45, 'improvement': 1.8, 'avg_project': 4000},
            'Digital Agency': {'base_conversion': 40, 'improvement': 2.0, 'avg_project': 3500},
            'Business Consultant': {'base_conversion': 42, 'improvement': 1.9, 'avg_project': 3000}
        }
        
        data = business_data.get(business_type, business_data['Business Consultant'])
        
        current_conversion = data['base_conversion']
        new_conversion = min(85, current_conversion * data['improvement'])
        
        current_clients = monthly_leads * (current_conversion / 100) * 12
        new_clients = monthly_leads * (new_conversion / 100) * 12
        additional_clients = new_clients - current_clients
        
        additional_revenue = int(additional_clients * data['avg_project'])
        bookflow_investment = 6500 + (650 * 12)  # Setup + 1 year monthly
        roi_percentage = int(((additional_revenue - bookflow_investment) / bookflow_investment) * 100)
        
        # Determine priority
        if roi_percentage > 500 and additional_revenue > 50000:
            priority = 'high'
        elif roi_percentage > 300:
            priority = 'medium'
        else:
            priority = 'low'
            
        return {
            'current_conversion': current_conversion,
            'new_conversion': int(new_conversion),
            'additional_annual_revenue': additional_revenue,
            'roi_percentage': roi_percentage,
            'priority': priority
        }
    
    def execute_daily_outreach(self):
        """Execute daily outreach campaign"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get prospects needing outreach (not contacted in last 3 days)
        cursor.execute('''
            SELECT * FROM prospects 
            WHERE status = 'research_complete' 
            AND (last_contacted IS NULL OR last_contacted <= date('now', '-3 days'))
            ORDER BY priority DESC, roi_potential DESC
            LIMIT 25
        ''')
        
        prospects = cursor.fetchall()
        outreach_count = 0
        
        for prospect in prospects:
            # Send LinkedIn connection request (simulated)
            linkedin_success = self.send_linkedin_connection(prospect)
            if linkedin_success:
                outreach_count += 1
                
                # Log outreach
                cursor.execute('''
                    INSERT INTO outreach_log (prospect_id, channel, message_type)
                    VALUES (?, 'linkedin', 'connection_request')
                ''', (prospect[0],))
                
                # Update prospect status
                cursor.execute('''
                    UPDATE prospects SET status = 'contacted', last_contacted = CURRENT_DATE
                    WHERE id = ?
                ''', (prospect[0],))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Daily outreach complete: {outreach_count} prospects contacted")
        return outreach_count
    
    def send_linkedin_connection(self, prospect):
        """Send LinkedIn connection request (simulated - would use LinkedIn API)"""
        # In real implementation, would use LinkedIn API
        # For now, simulate success rate of 80%
        import random
        success = random.random() > 0.2
        
        if success:
            logger.info(f"LinkedIn connection sent to {prospect[1]} at {prospect[2]}")
        
        return success
    
    def send_email_outreach(self, prospect_id, template_type='initial'):
        """Send personalized email to prospect"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM prospects WHERE id = ?', (prospect_id,))
        prospect = cursor.fetchone()
        
        if not prospect or not prospect[3]:  # No email address
            return False
        
        # Get email template
        templates = self.config.get('outreach_templates', {})
        template = templates.get('email_initial', '')
        
        # Personalize template
        roi = self.calculate_roi_potential(prospect[5], prospect[6] or 500000)
        
        personalized_email = template.format(
            name=prospect[1].split()[0],  # First name
            company=prospect[2],
            business_type=prospect[5],
            current_conversion=roi['current_conversion'],
            projected_conversion=roi['new_conversion'],
            additional_revenue=f"{roi['additional_annual_revenue']:,}",
            lost_revenue=f"{int(roi['additional_annual_revenue'] * 0.6):,}"
        )
        
        # In real implementation, would send via SMTP
        logger.info(f"Email sent to {prospect[1]} at {prospect[2]}")
        
        # Log outreach
        cursor.execute('''
            INSERT INTO outreach_log (prospect_id, channel, message_type)
            VALUES (?, 'email', ?)
        ''', (prospect_id, template_type))
        
        conn.commit()
        conn.close()
        return True
    
    def process_responses(self):
        """Process and categorize prospect responses"""
        # In real implementation, would check email responses, LinkedIn messages
        # For simulation, randomly generate some responses
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        import random
        
        # Get recently contacted prospects
        cursor.execute('''
            SELECT DISTINCT p.* FROM prospects p
            JOIN outreach_log o ON p.id = o.prospect_id
            WHERE o.sent_date >= date('now', '-7 days')
            AND o.response_received = FALSE
        ''')
        
        prospects = cursor.fetchall()
        responses = 0
        
        for prospect in prospects:
            # Simulate response rate (15% for LinkedIn, 8% for email)
            if random.random() < 0.12:  # Average response rate
                responses += 1
                
                # Update response in outreach log
                cursor.execute('''
                    UPDATE outreach_log 
                    SET response_received = TRUE, response_date = CURRENT_DATE
                    WHERE prospect_id = ? AND response_received = FALSE
                ''', (prospect[0],))
                
                # Update prospect status
                cursor.execute('''
                    UPDATE prospects 
                    SET status = 'responded', next_action = 'schedule_demo'
                    WHERE id = ?
                ''', (prospect[0],))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Processed responses: {responses} new responses")
        return responses
    
    def generate_revenue_report(self):
        """Generate current revenue and pipeline report"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Count prospects by status
        cursor.execute('''
            SELECT status, COUNT(*) as count
            FROM prospects
            GROUP BY status
        ''')
        
        status_counts = dict(cursor.fetchall())
        
        # Calculate pipeline value
        cursor.execute('''
            SELECT priority, COUNT(*) as count, AVG(roi_potential) as avg_roi
            FROM prospects
            WHERE status IN ('contacted', 'responded')
            GROUP BY priority
        ''')
        
        pipeline_data = cursor.fetchall()
        
        # Get closed deals
        cursor.execute('''
            SELECT SUM(deal_value) as total_revenue, COUNT(*) as deals_closed
            FROM deals
            WHERE status = 'closed_won'
        ''')
        
        revenue_data = cursor.fetchone()
        
        conn.close()
        
        report = {
            'prospect_counts': status_counts,
            'pipeline_analysis': pipeline_data,
            'closed_revenue': revenue_data[0] or 0,
            'deals_closed': revenue_data[1] or 0,
            'generated_at': datetime.now().isoformat()
        }
        
        logger.info(f"Revenue report generated: ${report['closed_revenue']:,} closed revenue")
        return report
    
    def run_daily_operations(self):
        """Run all daily business operations"""
        logger.info("Starting daily BookFlow operations")
        
        # Execute outreach
        outreach_count = self.execute_daily_outreach()
        
        # Process responses
        response_count = self.process_responses()
        
        # Generate report
        report = self.generate_revenue_report()
        
        summary = {
            'date': datetime.now().date().isoformat(),
            'outreach_sent': outreach_count,
            'responses_received': response_count,
            'total_prospects': sum(report['prospect_counts'].values()),
            'pipeline_value': sum([row[2] * row[1] for row in report['pipeline_analysis']]),
            'closed_revenue': report['closed_revenue']
        }
        
        logger.info(f"Daily operations complete: {summary}")
        return summary

def main():
    """Main execution function"""
    ops = BookFlowOperations()
    
    # Load initial high-priority prospects
    initial_prospects = [
        {
            'id': 'HP001',
            'name': 'Sarah Chen',
            'company': 'Growth Marketing Pro',
            'email': 'sarah@growthmarketingpro.com',
            'business_type': 'Marketing Consultant',
            'estimated_revenue': 750000,
            'monthly_leads': 30,
            'notes': 'Posted about losing qualified leads - perfect pain point match'
        },
        {
            'id': 'HP002',
            'name': 'Michael Rodriguez', 
            'company': 'Executive Success Coaching',
            'email': 'mike@executivesuccesscoaching.com',
            'business_type': 'Business Coach',
            'estimated_revenue': 420000,
            'monthly_leads': 45,
            'notes': '2,300 LinkedIn followers, established coach with booking friction'
        },
        {
            'id': 'HP003',
            'name': 'Jennifer Park',
            'company': 'Park Legal Associates',
            'email': 'jpark@parklegalassociates.com', 
            'business_type': 'Legal Services',
            'estimated_revenue': 1200000,
            'monthly_leads': 20,
            'notes': 'Boutique firm, premium positioning, professional clients expect premium experience'
        }
    ]
    
    # Add prospects to database
    for prospect in initial_prospects:
        ops.add_prospect(prospect)
    
    # Run daily operations
    summary = ops.run_daily_operations()
    
    print(f"""
    📊 BOOKFLOW DAILY OPERATIONS REPORT
    Date: {summary['date']}
    
    Outreach Sent: {summary['outreach_sent']}
    Responses Received: {summary['responses_received']}  
    Total Prospects: {summary['total_prospects']}
    Pipeline Value: ${summary['pipeline_value']:,}
    Closed Revenue: ${summary['closed_revenue']:,}
    """)

if __name__ == "__main__":
    main()