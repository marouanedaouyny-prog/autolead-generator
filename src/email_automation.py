import sqlite3
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import os
import logging


class EmailMarketingAutomation:
    """
    Email marketing automation for customer follow-ups.
    
    Features:
    - Customer database management
    - Welcome emails after purchase
    - Follow-up emails
    - Newsletter campaigns
    """
    
    def __init__(self, db_path='customers.db'):
        """
        Initialize the email automation.
        
        Args:
            db_path: Path to the SQLite database
        """
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.create_table()
        
        # SMTP Configuration (from environment variables)
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.sender_email = os.getenv('SENDER_EMAIL')
        self.sender_password = os.getenv('SENDER_PASSWORD')
        self.use_tls = os.getenv('SMTP_USE_TLS', 'true').lower() == 'true'
        
        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s [%(name)s] %(levelname)s: %(message)s'
        )
        self.logger = logging.getLogger('EmailAutomation')
    
    def create_table(self):
        """Create customers table if not exists."""
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE,
                name TEXT,
                purchase_date TIMESTAMP,
                list_name TEXT,
                last_contact TIMESTAMP,
                stripe_session_id TEXT,
                newsletter_subscribed INTEGER DEFAULT 1
            )
        ''')
        self.conn.commit()
    
    def add_customer(self, email, name, list_name, stripe_session_id=None):
        """
        Add a new customer after purchase.
        
        Args:
            email: Customer email
            name: Customer name (optional)
            list_name: Name of the purchased list
            stripe_session_id: Stripe session ID (optional)
        """
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO customers (email, name, purchase_date, list_name, last_contact, stripe_session_id)
                VALUES (?, ?, datetime("now"), ?, datetime("now"), ?)
            ''', (email, name, list_name, stripe_session_id))
            self.conn.commit()
            self.logger.info(f"Customer added: {email}")
            
            # Send welcome email
            self.send_welcome_email(email, name, list_name)
            
            return True
        except sqlite3.IntegrityError:
            self.logger.info(f"Customer already exists: {email}")
            return False
    
    def get_customer(self, email):
        """Get customer by email."""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM customers WHERE email = ?', (email,))
        return cursor.fetchone()
    
    def get_customers_for_followup(self, days_after=7):
        """
        Get customers eligible for follow-up emails.
        
        Args:
            days_after: Number of days after purchase
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT email, name, list_name FROM customers 
            WHERE julianday('now') - julianday(purchase_date) = ?
        """, (days_after,))
        return cursor.fetchall()
    
    def send_followup(self, days_after=7):
        """Send follow-up emails to customers."""
        customers = self.get_customers_for_followup(days_after)
        
        for email, name, list_name in customers:
            subject = f"Enjoyed our {list_name}? Check out our new lists!"
            body = self.get_followup_email_template(name, list_name)
            self.send_email(email, subject, body)
    
    def send_welcome_email(self, email, name, list_name):
        """Send welcome email immediately after purchase."""
        subject = f"Thank you for your purchase - {list_name}"
        body = self.get_welcome_email_template(name, list_name)
        self.send_email(email, subject, body)
    
    def get_welcome_email_template(self, name, list_name):
        """Get the welcome email template."""
        return f"""
        Hi {name or 'there'},
        
        Thank you for purchasing {list_name}!
        
        Your download should start automatically. If it doesn't, 
        please reply to this email and we'll send you the file directly.
        
        What's next:
        - Check out our other lead lists
        - Get exclusive updates
        - Share feedback to improve our service
        
        We hope you find our data valuable for your business!
        
        Best regards,
        The AutoLead Team
        
        ---
        P.S. Reply to this email if you have any questions or need help.
        """
    
    def get_followup_email_template(self, name, list_name):
        """Get the follow-up email template."""
        return f"""
        Hi {name or 'there'},
        
        Thank you for purchasing our {list_name}!
        
        We hope you found it valuable. Have you had a chance to use the leads?
        
        We've just added new lists that might interest you:
        - Doctors in Marseille
        - Real Estate Agents in Paris
        - Restaurants in Lyon
        
        Get 20% off your next purchase with code: WELCOME20
        
        Best regards,
        The AutoLead Team
        """
    
    def send_email(self, to_email, subject, body):
        """
        Send an email.
        
        Args:
            to_email: Recipient email
            subject: Email subject
            body: Email body
        """
        if not self.sender_email or not self.sender_password:
            self.logger.warning(f"Email not configured. Would send to {to_email}: {subject}")
            # Log the email instead of sending
            self.logger.info(f"Email content: {body[:200]}...")
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                if self.use_tls:
                    server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            self.logger.info(f"Email sent to {to_email}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error sending email to {to_email}: {e}")
            return False
    
    def send_newsletter(self, subject, body, exclude_recent_days=7):
        """
        Send newsletter to all subscribers.
        
        Args:
            subject: Newsletter subject
            body: Newsletter body
            exclude_recent_days: Don't send to customers who purchased in the last N days
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT email FROM customers 
            WHERE newsletter_subscribed = 1
            AND julianday('now') - julianday(purchase_date) > ?
        """, (exclude_recent_days,))
        
        subscribers = cursor.fetchall()
        
        sent_count = 0
        for (email,) in subscribers:
            if self.send_email(email, subject, body):
                sent_count += 1
        
        self.logger.info(f"Newsletter sent to {sent_count} subscribers")
        return sent_count
    
    def update_last_contact(self, email):
        """Update the last contact timestamp for a customer."""
        cursor = self.conn.cursor()
        cursor.execute(
            'UPDATE customers SET last_contact = datetime("now") WHERE email = ?',
            (email,)
        )
        self.conn.commit()
    
    def unsubscribe(self, email):
        """Unsubscribe a customer from emails."""
        cursor = self.conn.cursor()
        cursor.execute(
            'UPDATE customers SET newsletter_subscribed = 0 WHERE email = ?',
            (email,)
        )
        self.conn.commit()
    
    def get_stats(self):
        """Get email statistics."""
        cursor = self.conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM customers')
        total = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM customers WHERE newsletter_subscribed = 1')
        subscribers = cursor.fetchone()[0]
        
        return {
            'total_customers': total,
            'newsletter_subscribers': subscribers,
            'unsubscribed': total - subscribers
        }
    
    def close(self):
        """Close database connection."""
        self.conn.close()


def send_purchase_notification(email, name, list_name):
    """
    Convenience function to send purchase notification.
    
    Args:
        email: Customer email
        name: Customer name
        list_name: Purchased list name
    """
    automation = EmailMarketingAutomation()
    automation.add_customer(email, name, list_name)
    automation.close()


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python email_automation.py welcome <email> <name> <list_name>")
        print("  python email_automation.py followup")
        print("  python email_automation.py stats")
        sys.exit(1)
    
    action = sys.argv[1]
    automation = EmailMarketingAutomation()
    
    if action == 'welcome' and len(sys.argv) >= 5:
        automation.send_welcome_email(sys.argv[2], sys.argv[3], sys.argv[4])
    elif action == 'followup':
        automation.send_followup()
    elif action == 'stats':
        print(automation.get_stats())
    else:
        print("Unknown action")
    
    automation.close()
