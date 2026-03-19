# AutoLead Generator

An automated lead generation and sales system that scrapes public data, cleans it, and sells it through a simple platform.

## Features

- **Automated Scraping**: Extract data from Google Maps, Yellow Pages, and other directories
- **Data Cleaning & Deduplication**: Remove duplicates and standardize formats
- **CSV/Excel Export**: Ready-to-use formatted files
- **Stripe Integration**: Accept payments seamlessly
- **Email Automation**: Automatic welcome and follow-up emails
- **Scheduled Updates**: Automated weekly scraping and cleaning

## Project Structure

```
autolead/
├── lead_scraper/           # Scrapy project
│   ├── lead_scraper/
│   │   ├── spiders/        # Scrapy spiders
│   │   ├── items.py        # Data items
│   │   ├── pipelines.py    # Data pipelines
│   │   └── settings.py     # Spider settings
│   └── scrapy.cfg
├── src/
│   ├── app.py              # Flask backend API
│   ├── cleaner.py          # Data cleaning module
│   ├── scheduler.py        # Automation scheduler
│   └── email_automation.py # Email marketing
├── frontend/               # React application
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── App.jsx        # Main app
│   │   └── index.js       # Entry point
│   └── package.json
├── data/                   # Data storage
├── requirements.txt        # Python dependencies
└── README.md
```

## Quick Start

### 1. Install Dependencies

```
bash
# Install Python dependencies
pip install -r requirements.txt

# Install frontend dependencies
cd frontend
npm install
```

### 2. Configure Environment

Copy `.env.example` to `.env` and fill in your API keys:

```
bash
cp .env.example .env
# Edit .env with your Stripe keys and SMTP settings
```

### 3. Scrape Data

```
bash
# Run the Google Maps spider
cd lead_scraper
scrapy crawl google_maps -a query="italian restaurants" -a location="Paris" -o ../data/restaurants_paris.json
```

### 4. Clean Data

```
bash
# Clean and process scraped data
python src/cleaner.py data/restaurants_paris.json data/restaurants_paris_clean.csv 4.5
```

### 5. Start Backend

```
bash
python src/app.py
```

The API will be available at http://localhost:5000

### 6. Start Frontend

```
bash
cd frontend
npm start
```

The frontend will be available at http://localhost:3000

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/products` | GET | List all products |
| `/api/products/<id>` | GET | Get product details |
| `/api/download/<id>` | GET | Download lead file |
| `/api/create-checkout-session` | POST | Create Stripe checkout |
| `/api/verify-purchase` | POST | Verify payment |
| `/api/webhook` | POST | Stripe webhook |

## Usage Examples

### Run Scheduler

```
bash
# Run as daemon (scheduled daily at 3 AM)
python src/scheduler.py --daemon

# Run once
python src/scheduler.py --query "italian restaurants" --location "Paris" --max-items 50
```

### Clean Data

```
bash
python src/cleaner.py input.json output.csv 4.5
```

### Send Welcome Email

```
bash
python src/email_automation.py welcome customer@example.com "John Doe" "Italian Restaurants Paris"
```

## Configuration

### Google Maps Scraping

The spider uses Selenium to scrape Google Maps. Make sure you have Chrome browser installed.

### Stripe Integration

1. Create a Stripe account at https://stripe.com
2. Get your API keys from the Stripe Dashboard
3. Add keys to `.env` file

### Email Automation

For email functionality, configure SMTP settings in `.env`:

- Use Gmail with App Password (not your regular password)
- Enable 2FA and generate an App Password

## Legal Considerations

- Respect `robots.txt` and terms of service
- Don't scrape at excessive frequency
- Comply with GDPR for European data
- Use data for professional purposes only

## License

MIT License
