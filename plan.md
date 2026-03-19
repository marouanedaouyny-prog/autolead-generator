# Plan #3: The Data-Sitter – Sell Leads Without Doing Anything

---

## Executive Summary

This is the **third and final plan** in our series: the **Data-Sitter** – an automated lead generation and sales system. This is an exciting project because it transforms public data into revenue, and everything can run autonomously once launched.

---

## 📊 Project Overview: AutoLead – Your Automated Lead Generation Robot

### The Concept in 2 Minutes

You create a Python script that scrapes online directories, Yellow Pages, public LinkedIn profiles, or open databases to extract valuable information: names, emails, phone numbers, addresses. Then, you clean this data, organize it into a CSV or Excel file, and sell it to professionals who need prospects (salespeople, recruiters, craftsmen, real estate agents).

**This is literally a goldmine**: companies pay premium prices for lists of potential customers. And you automate everything.

---

## 📄 PRD: AutoLead – The Robot That Generates Leads for You

### 1. Project Overview

- **Project Name**: AutoLead Generator
- **Objective**: Create an automated system that scrapes niche data, cleans it, and sells it through a simple platform.
- **Target Audience**:
  - **Phase 1**: Yourself (direct file sales)
  - **Phase 2**: SaaS subscription for others to generate their own leads
- **Value Proposition**: Time savings for professionals, fresh and qualified data
- **Monetization**:
  - CSV/Excel file sales on **Gumroad** or **Etsy** ($5-20 per file)
  - Monthly subscription for automatic updates access
  - Custom scraping service on demand

### 2. Core Features (MVP)

1. **Automated Scraping**: Automatic data extraction from specific sources (e.g., Yellow Pages, Google Maps, specialized directories)
2. **Structured Extraction**: Name, phone, email, address, website, notes
3. **Data Cleaning & Deduplication**: Remove duplicates and standardize formats
4. **CSV/Excel Export**: Ready-to-use formatted files
5. **Automatic Updates**: Weekly updates to ensure data freshness
6. **Minimal Website**: Sales page with automatic download after payment

### 3. Technical Stack

| Component | Technology |
|-----------|------------|
| **Scraping** | `requests` + `BeautifulSoup` (static sites), `Scrapy` (robust), `Selenium` (dynamic) - *Scrapy recommended for large-scale crawling* |
| **Backend API** | Flask or FastAPI (file serving and payment handling) |
| **Frontend** | React (simple landing page) or static HTML with purchase form |
| **Database** | SQLite (simple) or PostgreSQL (scalable) |
| **Scheduling** | `schedule` library or cron jobs |
| **Payments** | Stripe / Gumroad / Buy Me a Coffee |
| **Hosting** | PythonAnywhere / Heroku / Render (free or low-cost) |

### 4. Advanced Features (Future Enhancements)

- Email enrichment using APIs like Hunter.io, Snov.io
- Multi-niche support (restaurants, real estate, B2B, freelancers)
- User dashboard for custom lead generation
- API access for power users
- White-label options for agencies

---

## 🏗️ System Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   DATA SOURCE   │────▶│   SCRAPER       │────▶│   DATABASE     │
│ (directories,   │     │ (Scrapy, runs   │     │ (SQLite stores │
│  maps, yellow   │     │  weekly)        │     │  contacts)      │
│  pages)         │     └─────────────────┘     └─────────────────┘
└─────────────────┘                                    │
                                                         │
                                                         ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   CUSTOMER      │◀────│   WEBSITE       │◀────│   EXPORT       │
│ (purchases      │     │ (React + Stripe)│     │ (CSV/Excel)    │
│  the file)      │     └─────────────────┘     └─────────────────┘
└─────────────────┘
```

### Architecture Components Detail

1. **Data Sources Layer**
   - Google Maps (reviews, business info)
   - Yellow Pages / Pages Jaunes
   - LinkedIn (public profiles)
   - Industry-specific directories
   - Government databases (open data)

2. **Processing Layer**
   - Scraping engine (Scrapy spiders)
   - Data cleaning pipeline (pandas)
   - Deduplication logic
   - Data enrichment module

3. **Storage Layer**
   - SQLite/PostgreSQL for structured data
   - File storage for exports
   - Backup system for historical data

4. **Delivery Layer**
   - Web application (React + Flask)
   - Payment gateway integration
   - Automated email delivery
   - Download management

---

## 🛠️ Step-by-Step Implementation Guide

### Day 1-2: Niche Selection and Basic Scraper

#### Choosing Your Niche

Look for sectors where professionals need prospects:
- **Restaurants** → list of restaurants with emails
- **Real Estate** → property owners looking to sell
- **B2B Sales** → companies with decision makers
- **Freelancers** → developer/designer profiles
- **Healthcare** → doctors, dentists, clinics
- **Home Services** → plumbers, electricians, HVAC

#### Concrete Example

Scrape Italian restaurants in Paris with rating > 4.5 on Google Maps.

#### Scraper Code with Scrapy

Create a Scrapy project:

```
bash
pip install scrapy
scrapy startproject lead_scraper
cd lead_scraper
scrapy genspider google_maps "maps.google.com"
```

Edit `spiders/google_maps.py`:

```
python
import scrapy
from scrapy.selector import Selector
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import time
import re

class GoogleMapsSpider(scrapy.Spider):
    name = 'google_maps'
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        self.driver = webdriver.Chrome(options=chrome_options)
    
    def start_requests(self):
        # Search URL for Italian restaurants Paris
        url = "https://www.google.com/maps/search/restaurants+italiens+Paris/@48.8566,2.3522,12z"
        yield scrapy.Request(url=url, callback=self.parse)
    
    def parse(self, response):
        self.driver.get(response.url)
        time.sleep(5)
        
        # Scroll to load more results
        for _ in range(3):
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
        
        # Get elements
        items = self.driver.find_elements(By.CSS_SELECTOR, "div[role='article']")
        
        for item in items[:50]:  # Limit for testing
            try:
                name = item.find_element(By.CSS_SELECTOR, ".fontHeadlineSmall").text
            except:
                name = ""
            
            try:
                rating = item.find_element(By.CSS_SELECTOR, ".fontBodyMedium > span[aria-hidden='true']").text
            except:
                rating = ""
            
            try:
                address = item.find_element(By.CSS_SELECTOR, ".fontBodyMedium > span[jsinstance]").text
            except:
                address = ""
            
            yield {
                'name': name,
                'rating': rating,
                'address': address,
                'source': 'google_maps'
            }
    
    def closed(self, reason):
        self.driver.quit()
```

Run the spider:

```
bash
scrapy crawl google_maps -o restaurants_paris.json
```

You get a JSON file with ~50 restaurants.

---

### Day 3: Data Cleaning and Enrichment

Use `pandas` to clean, deduplicate, and add missing information (email, phone). For emails, you can use complementary scraping techniques (visit restaurant website) or email lookup APIs (Hunter, Snov.io - free with limits).

Create `cleaner.py`:

```
python
import pandas as pd
import re

def clean_data(input_file, output_file):
    """
    Clean and process scraped data.
    
    Args:
        input_file: Path to input JSON file
        output_file: Path to output CSV file
    """
    df = pd.read_json(input_file)
    
    # Remove duplicates based on name
    df.drop_duplicates(subset='name', inplace=True)
    
    # Extract postal code from address
    df['postal_code'] = df['address'].apply(
        lambda x: re.search(r'(\d{5})', x).group(1) if re.search(r'(\d{5})', x) else ''
    )
    
    # Filter restaurants with rating > 4.5
    df = df[df['rating'].astype(float) > 4.5]
    
    # Save to CSV
    df.to_csv(output_file, index=False)
    print(f"Cleaned file: {len(df)} restaurants saved.")

if __name__ == '__main__':
    clean_data('restaurants_paris.json', 'restaurants_paris_top.csv')
```

#### Additional Cleaning Functions

```
python
def enrich_with_email(df, website_column='website'):
    """Enrich data with email addresses from websites."""
    # Using Hunter.io API or web scraping
    pass

def validate_phone_numbers(df, phone_column='phone'):
    """Validate and standardize phone numbers."""
    df['phone_clean'] = df[phone_column].apply(
        lambda x: re.sub(r'[^\d+]', '', str(x)) if x else ''
    )
    return df

def add_geolocation(df, address_column='address'):
    """Add latitude/longitude coordinates."""
    # Using Google Geocoding API
    pass
```

---

### Day 4: Automate Updates

Create `scheduler.py` that runs scraping and cleaning every week, and archives old versions.

```
python
import schedule
import time
import subprocess
from datetime import datetime
import os

class LeadUpdateScheduler:
    """Scheduler for automated lead generation updates."""
    
    def __init__(self):
        self.data_dir = 'data'
        os.makedirs(self.data_dir, exist_ok=True)
    
    def run_scraper(self):
        """Execute the scraper and generate new leads."""
        timestamp = datetime.now().strftime('%Y%m%d')
        output_file = f"{self.data_dir}/raw_{timestamp}.json"
        
        print(f"[{datetime.now()}] Starting scraper...")
        subprocess.run([
            "scrapy", "crawl", "google_maps", 
            "-o", output_file
        ])
        
        # Run cleaner
        subprocess.run(["python", "cleaner.py"])
        print("Scraping completed.")
    
    def archive_old_data(self):
        """Archive old data files for reference."""
        timestamp = datetime.now().strftime('%Y%m%d')
        # Archive logic here
        print(f"[{datetime.now()}] Data archived.")
    
    def start(self):
        """Start the scheduling loop."""
        # Schedule every Monday at 3 AM
        schedule.every().monday.at("03:00").do(self.run_scraper)
        schedule.every().monday.at("03:30").do(self.archive_old_data)
        
        # Also run on startup
        self.run_scraper()
        
        while True:
            schedule.run_pending()
            time.sleep(60)

if __name__ == '__main__':
    scheduler = LeadUpdateScheduler()
    scheduler.start()
```

---

### Day 5: Create a Simple Sales Website with React

We'll create a minimalist landing page that showcases the file, a Stripe purchase button, and automatic download after payment.

#### Backend Flask for Download Management (`app.py`)

```
python
from flask import Flask, send_file, jsonify, request
from flask_cors import CORS
import stripe
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Configuration
stripe.api_key = os.getenv('STRIPE_SECRET_KEY')
DATA_FILE = 'data/restaurants_paris_top.csv'

@app.route('/api/download', methods=['GET'])
def download_file():
    """
    Download the lead file.
    In production, verify payment via session_id from Stripe.
    """
    # For demo: direct download
    # In production: verify payment token/session
    return send_file(
        DATA_FILE, 
        as_attachment=True, 
        download_name=f'restaurants_paris_{datetime.now().strftime("%Y%m%d")}.csv'
    )

@app.route('/api/create-checkout-session', methods=['POST'])
def create_checkout():
    """Create a Stripe checkout session."""
    try:
        data = request.get_json()
        product_name = data.get('product_name', 'Restaurants Italians Paris (Top ratings)')
        price = data.get('price', 1000)  # in cents
        
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'eur',
                    'product_data': {'name': product_name},
                    'unit_amount': price,
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url='https://yoursite.com/success?session_id={CHECKOUT_SESSION_ID}',
            cancel_url='https://yoursite.com/cancel',
        )
        return jsonify({'id': session.id})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/products', methods=['GET'])
def list_products():
    """List available lead products."""
    products = [
        {
            'id': 'restaurants_paris',
            'name': 'Italian Restaurants Paris (Top Ratings)',
            'description': '50 restaurants rated > 4.5 on Google Maps',
            'price': 1000,  # cents
            'count': 50
        },
        {
            'id': 'plumbers_lyon',
            'name': 'Plumbers in Lyon',
            'description': '100 plumbers with contact details',
            'price': 1500,
            'count': 100
        }
    ]
    return jsonify(products)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

#### Frontend React (BuyButton.jsx)

```
jsx
import React, { useState } from 'react';
import { loadStripe } from '@stripe/stripe-js';

const stripePromise = loadStripe('pk_test_your_public_key');

const BuyButton = ({ product }) => {
  const [loading, setLoading] = useState(false);

  const handleClick = async () => {
    setLoading(true);
    try {
      const stripe = await stripePromise;
      
      // Create checkout session
      const response = await fetch('http://localhost:5000/api/create-checkout-session', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          product_name: product.name,
          price: product.price
        })
      });
      
      const session = await response.json();
      
      // Redirect to Stripe
      await stripe.redirectToCheckout({ sessionId: session.id });
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ textAlign: 'center', padding: '50px' }}>
      <h1>{product.name}</h1>
      <p>{product.description}</p>
      <p style={{ fontSize: '24px', fontWeight: 'bold' }}>
        €{(product.price / 100).toFixed(2)}
      </p>
      <button 
        onClick={handleClick} 
        disabled={loading}
        style={{ 
          padding: '15px 30px', 
          fontSize: '18px',
          backgroundColor: '#6772e5',
          color: 'white',
          border: 'none',
          borderRadius: '4px',
          cursor: loading ? 'not-allowed' : 'pointer'
        }}
      >
        {loading ? 'Processing...' : 'Buy Now'}
      </button>
    </div>
  );
};

export default BuyButton;
```

#### Landing Page Component (App.jsx)

```
jsx
import React from 'react';
import BuyButton from './BuyButton';

const products = [
  {
    id: 'restaurants_paris',
    name: 'Italian Restaurants Paris (Top Ratings)',
    description: '50 restaurants rated > 4.5 on Google Maps with contact details',
    price: 1000,
    count: 50
  },
  {
    id: 'plumbers_lyon',
    name: 'Plumbers in Lyon',
    description: '100 plumbers with phone numbers and addresses',
    price: 1500,
    count: 100
  }
];

function App() {
  return (
    <div className="App" style={{ maxWidth: '800px', margin: '0 auto', padding: '20px' }}>
      <header style={{ textAlign: 'center', marginBottom: '40px' }}>
        <h1>AutoLead Generator</h1>
        <p>Premium lead lists for professionals</p>
      </header>
      
      <div style={{ display: 'grid', gap: '20px' }}>
        {products.map(product => (
          <div key={product.id} style={{ 
            border: '1px solid #ddd', 
            padding: '20px', 
            borderRadius: '8px' 
          }}>
            <BuyButton product={product} />
          </div>
        ))}
      </div>
    </div>
  );
}

export default App;
```

---

### Day 6: Email Marketing Automation

Once customers purchase, collect their emails (via Stripe or form) and send automated emails for:
- Thank you messages
- Offering other lists
- Free update in 1 month

Use `smtplib` or services like SendGrid (free 100 emails/day).

Create `email_automation.py`:

```
python
import sqlite3
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import os

class EmailMarketingAutomation:
    """Email marketing automation for customer follow-ups."""
    
    def __init__(self, db_path='customers.db'):
        self.conn = sqlite3.connect(db_path)
        self.create_table()
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = 587
        self.sender_email = os.getenv('SENDER_EMAIL')
        self.sender_password = os.getenv('SENDER_PASSWORD')
    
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
                last_contact TIMESTAMP
            )
        ''')
        self.conn.commit()
    
    def add_customer(self, email, name, list_name):
        """Add a new customer after purchase."""
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO customers (email, name, purchase_date, list_name, last_contact)
                VALUES (?, ?, datetime("now"), ?, datetime("now"))
            ''', (email, name, list_name))
            self.conn.commit()
            print(f"Customer added: {email}")
        except sqlite3.IntegrityError:
            print(f"Customer already exists: {email}")
    
    def send_followup(self, days_after=7):
        """Send follow-up emails to customers."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT email, name, list_name FROM customers 
            WHERE julianday('now') - julianday(purchase_date) = ?
        """, (days_after,))
        customers = cursor.fetchall()
        
        for email, name, list_name in customers:
            subject = f"Enjoyed our {list_name}? Check out our new lists!"
            body = f"""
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
            self.send_email(email, subject, body)
    
    def send_welcome_email(self, email, name, list_name):
        """Send welcome email immediately after purchase."""
        subject = f"Thank you for your purchase - {list_name}"
        body = f"""
        Hi {name or 'there'},
        
        Thank you for purchasing {list_name}!
        
        Your download should start automatically. If it doesn't, 
        click the link below:
        
        [Download Link]
        
        What's next:
        - Check out our other lead lists
        - Get exclusive updates
        - Share feedback to improve our service
        
        Best regards,
        The AutoLead Team
        """
        self.send_email(email, subject, body)
    
    def send_email(self, to_email, subject, body):
        """Send an email."""
        if not self.sender_email:
            print(f"Email not configured. Would send to {to_email}: {subject}")
            return
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            print(f"Email sent to {to_email}")
        except Exception as e:
            print(f"Error sending email: {e}")
    
    def close(self):
        """Close database connection."""
        self.conn.close()
```

---

### Day 7: Launch and First Dollar

#### Concrete Actions to Get Your First Buyer

1. **Deploy Your Site**
   - Use Vercel for frontend
   - Use Render for backend
   - Set up Stripe in test mode

2. **Create Gumroad Account** (backup option - simpler for beginners)

3. **Promote Your Offer**
   - Post in Facebook groups for restaurateurs or salespeople
   - Share on LinkedIn: "I've compiled a list of the 50 best Italian restaurants in Paris with contacts. Who's interested?"
   - Send cold emails to food influencers (offer free in exchange for shoutout)

4. **Use Your Scraping Bot**
   - Generate a new list every week
   - Offer subscription plans

---

## 💰 How to Earn Your First Dollar with This Project

### 7-Day Strategy

| Day | Action |
|-----|--------|
| 1 | Choose a niche (e.g., Italian restaurants Paris) |
| 2 | Code scraper and extract 100-200 results |
| 3 | Clean data and format as CSV |
| 4 | Create simple sales page (React + Stripe) |
| 5 | Set up automation for updates |
| 6 | Write marketing emails and configure sending |
| 7 | Launch promotion → first purchase = first $ |

### Revenue Examples

| Product | Price | Sales/Month | Revenue |
|---------|-------|-------------|---------|
| Restaurant list (50 contacts) | $10 | 5 | $50 |
| Plumber list (100 contacts) | $15 | 3 | $45 |
| Real Estate leads (50) | $20 | 2 | $40 |
| **Total** | | | **$135/month** |

With weekly new lists and subscriptions, this can scale to $500-1000+/month.

---

## 📈 Improvements for Scaling

### Phase 2 Enhancements

1. **Multiple Niches**: Japanese restaurants, luxury hairdressers, lawyers in Lyon, etc.
2. **Subscription Model**: Access to all updated lists for $19/month
3. **Custom Interface**: Allow customers to order their own scraping
4. **Official APIs**: Use Google Places API, Yelp API for reliability and legality
5. **Email Enrichment Automation**: Use Hunter.io (free 100 requests/month)

### Advanced Features

```
python
# Future enhancement: API endpoint for custom scraping
@app.route('/api/custom-scrape', methods=['POST'])
def custom_scrape():
    """Allow customers to request custom lead lists."""
    data = request.get_json()
    niche = data.get('niche')
    location = data.get('location')
    filters = data.get('filters', {})
    
    # Queue the scraping job
    job_id = queue_scraping_job(niche, location, filters)
    return jsonify({'job_id': job_id, 'status': 'processing'})
```

---

## ⚠️ Legal and Best Practices

### Compliance Checklist

- ✅ Always respect `robots.txt` and terms of service
- ✅ Don't scrape at excessive frequency (rate limiting)
- ✅ If using personal data, understand GDPR (Europe)
- ✅ For professional data (name, pro phone), generally allowed for B2B
- ✅ Sell lists for professional purposes, not for spam

### Rate Limiting Example

```
python
# In your spider settings
DOWNLOAD_DELAY = 2  # Wait 2 seconds between requests
CONCURRENT_REQUESTS_PER_DOMAIN = 1  # One request at a time per domain
AUTOTHROTTLE_ENABLED = True  # Auto-adjust based on server response
```

### Data Protection

- Don't store sensitive personal data unnecessarily
- Provide opt-out mechanisms for marketing emails
- Keep customer data secure
- Comply with local data protection laws

---

## 🎯 Why This Project is Perfect for You

| Benefit | Description |
|---------|-------------|
| ✅ **Zero Cost** | All open source, free hosting to start |
| ✅ **Real Learning** | Scraping, automation, digital marketing |
| ✅ **Passive Income** | Once system is in place, runs autonomously |
| ✅ **Scalability** | Add niches without extra effort |
| ✅ **Quick ROI** | First sales possible within days |
| ✅ **Valuable Skills** | Python, APIs, web development, marketing |

---

## 🚀 Ready to Start?

### Your Mission for the Next 24 Hours

1. ✅ Choose a simple niche (restaurants, hairdressers, plumbers in your city)
2. ✅ Install Scrapy and write your first spider
3. ✅ Extract a small list and clean it
4. ✅ Create a Stripe account and purchase button (test mode)
5. ✅ Share your offer in a targeted Facebook group - you might get your first buyer before Day 2!

### Quick Start Commands

```
bash
# Install dependencies
pip install scrapy pandas flask flask-cors stripe selenium webdriver-manager

# Create Scrapy project
scrapy startproject lead_scraper

# Run spider
scrapy crawl google_maps -o output.json

# Clean data
python cleaner.py

# Start web server
python app.py
```

---

## 📚 Additional Resources

- **Scrapy Documentation**: https://docs.scrapy.org/
- **Stripe Documentation**: https://stripe.com/docs
- **Selenium WebDriver**: https://www.selenium.dev/documentation/
- **Pandas Documentation**: https://pandas.pydata.org/
- **Hunter.io API**: https://hunter.io/api

---

## 📝 Project Structure

```
autolead/
├── lead_scraper/           # Scrapy project
│   ├── spiders/
│   │   └── google_maps.py
│   ├── items.py
│   ├── pipelines.py
│   └── settings.py
├── src/
│   ├── app.py              # Flask backend
│   ├── cleaner.py          # Data cleaning
│   ├── scheduler.py        # Automation
│   └── email_automation.py # Email marketing
├── data/                   # Data storage
│   └── raw_*.json
├── frontend/               # React app
│   ├── src/
│   │   ├── components/
│   │   └── App.jsx
│   └── package.json
├── customers.db            # Customer database
├── requirements.txt        # Python dependencies
└── README.md
```

---

*This plan provides a complete roadmap to build an automated lead generation business. Start small, validate your niche, and scale systematically.*
