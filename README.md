# School Board Policy Scraper

A Python application for scraping publicly available school board policies from district websites and exporting them to CSV format.

## Features

- 🔍 Scrapes policies from school district websites
- 📊 Exports data to CSV with customizable fields
- 🎯 Supports both multi-page and single-page policy layouts
- 🛠️ Customizable for different website structures
- 💻 Interactive CLI and command-line modes
- 📝 Comprehensive logging and error handling

## CSV Output Fields

The scraper extracts and organizes policies into the following fields:

- **Book** - Policy book or category
- **Section** - Policy section
- **Title** - Policy title
- **Code** - Policy code/identifier
- **Status** - Policy status (Active, Revised, etc.)
- **Adopted** - Date policy was adopted
- **Number** - Policy number
- **Policy Wording** - Full text of the policy

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. **Clone or download this repository**

```bash
git clone <repository-url>
cd policyScraper
```

2. **Create a virtual environment (recommended)**

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

## Usage

### Interactive Mode (Easiest)

Simply run the CLI without arguments for an interactive experience:

```bash
python cli.py
```

You'll be prompted to enter:
- The URL of the policy website
- Scraping mode (multi-page or single-page)
- Output filename
- Maximum number of policies (optional, for testing)

### Command-Line Mode

For automation or quick scraping, use command-line arguments:

```bash
# Basic usage
python cli.py --url https://example-district.com/policies

# With custom output filename
python cli.py --url https://example-district.com/policies -o my_policies.csv

# Single-page mode (when all policies are on one page)
python cli.py --url https://example-district.com/policies --single-page

# Limit number of policies (useful for testing)
python cli.py --url https://example-district.com/policies --max 10

# Verbose logging
python cli.py --url https://example-district.com/policies -v

# Quiet mode (errors only)
python cli.py --url https://example-district.com/policies -q
```

### Programmatic Usage

You can also use the scraper in your own Python scripts:

```python
from policy_scraper import scrape_policies

# Simple usage
csv_file = scrape_policies('https://example-district.com/policies')
print(f"Policies saved to: {csv_file}")

# With options
csv_file = scrape_policies(
    url='https://example-district.com/policies',
    output_file='policies.csv',
    single_page=False,
    max_policies=50
)
```

## Customization

Different school districts structure their websites differently. The scraper includes generic extraction logic, but you may need to customize it for your specific district.

### Creating a Custom Scraper

1. **Copy the template**

```bash
cp custom_scraper_template.py my_district_scraper.py
```

2. **Inspect the website**

- Open the district's policy website in your browser
- Right-click and select "Inspect" or "View Page Source"
- Identify the HTML elements containing policy information

3. **Modify the extraction methods**

Edit `my_district_scraper.py` and customize:
- `extract_policy_links()` - How to find links to individual policies
- `extract_policy_from_page()` - How to extract data from each policy page

4. **Run your custom scraper**

```python
python my_district_scraper.py
```

### Example: Custom Field Extraction

```python
def extract_policy_from_page(self, url, soup):
    policy = Policy()

    # Example: Extract from specific HTML structure
    policy.code = soup.select_one('.policy-number').get_text().strip()
    policy.title = soup.select_one('h1.title').get_text().strip()
    policy.policy_wording = soup.select_one('.policy-text').get_text().strip()

    # Extract from a metadata table
    for row in soup.select('.metadata tr'):
        label = row.select_one('th').get_text().lower()
        value = row.select_one('td').get_text().strip()

        if 'adopted' in label:
            policy.adopted = value
        elif 'status' in label:
            policy.status = value

    return policy
```

## Scraping Modes

### Multi-Page Mode (Default)

Use this when each policy has its own dedicated page:

```
Main Page → Links to individual policy pages
  ├── Policy 1 (separate page)
  ├── Policy 2 (separate page)
  └── Policy 3 (separate page)
```

### Single-Page Mode

Use this when all policies are listed on one page (often in a table):

```
Main Page
  ├── Table with all policies
  │   ├── Row 1: Policy details
  │   ├── Row 2: Policy details
  │   └── Row 3: Policy details
```

Enable with `--single-page` flag or select mode 2 in interactive mode.

## Troubleshooting

### No Policies Found

**Problem**: The scraper runs but finds 0 policies.

**Solutions**:
1. Check if the URL is correct and accessible
2. Try both scraping modes (multi-page vs single-page)
3. Check if the website requires JavaScript (see JavaScript section below)
4. Create a custom scraper for your specific district's HTML structure

### JavaScript-Heavy Websites

**Problem**: Website loads content dynamically with JavaScript.

**Solution**: The scraper includes Selenium support for JavaScript rendering:

```python
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Use Selenium instead of requests
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.get(url)
soup = BeautifulSoup(driver.page_source, 'lxml')
```

### Incomplete Policy Text

**Problem**: Some fields are empty or incomplete.

**Solutions**:
1. Inspect the website's HTML structure
2. Create a custom scraper with specific selectors
3. Check if content is in PDFs (may need PDF extraction)

### Rate Limiting / Blocking

**Problem**: Scraper is blocked after several requests.

**Solutions**:
1. Add delays between requests:
```python
import time
time.sleep(2)  # Wait 2 seconds between requests
```

2. The scraper includes a user-agent header, but you may need to rotate user agents or use proxies for large-scale scraping

### PDF Policies

**Problem**: Policies are in PDF format.

**Solution**: Add PDF extraction capability:

```bash
pip install PyPDF2
```

```python
import PyPDF2
# Add PDF extraction logic to custom scraper
```

## Legal and Ethical Considerations

- ✅ Only scrape publicly available information
- ✅ Respect robots.txt files
- ✅ Add delays between requests to avoid overloading servers
- ✅ Check the district's terms of service
- ❌ Do not attempt to access restricted or password-protected content
- ❌ Do not use scraped data in violation of copyright or privacy laws

## Project Structure

```
policyScraper/
├── cli.py                          # Command-line interface
├── policy_scraper.py               # Main scraper logic
├── custom_scraper_template.py     # Template for customization
├── requirements.txt                # Python dependencies
├── .gitignore                      # Git ignore rules
└── README.md                       # This file
```

## Contributing

Contributions are welcome! If you create a custom scraper for a specific school district that might be useful to others, consider contributing it back to the project.

## Support

If you encounter issues:

1. Check the troubleshooting section above
2. Review the verbose logs with `-v` flag
3. Inspect the website's HTML structure
4. Consider creating a custom scraper for your specific district

## License

This project is provided as-is for educational and research purposes.
