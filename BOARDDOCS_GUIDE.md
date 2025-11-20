# BoardDocs Scraper Guide

This guide is specifically for scraping school board policies from **BoardDocs** websites.

## What is BoardDocs?

BoardDocs (go.boarddocs.com) is one of the most popular platforms used by school districts for hosting board policies, agendas, and meeting materials. URLs typically look like:
- `https://go.boarddocs.com/state/district/Board.nsf/Public?open&id=policies`

## Why You Need a Special Scraper

BoardDocs websites load content dynamically using JavaScript, so the generic scraper won't work. The `boarddocs_scraper.py` file is specifically designed to handle BoardDocs sites.

## Installation

First, make sure you have Chrome installed on your computer (the scraper uses Chrome to load the pages).

Then, make sure your virtual environment is activated and dependencies are installed:

```bash
# Activate virtual environment (if not already activated)
source venv/bin/activate  # Mac/Linux
# or
venv\Scripts\activate  # Windows

# Make sure all dependencies are installed
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python boarddocs_scraper.py --url "https://go.boarddocs.com/in/tippe/Board.nsf/Public?open&id=policies"
```

### With Custom Output Filename

```bash
python boarddocs_scraper.py --url "https://go.boarddocs.com/in/tippe/Board.nsf/Public?open&id=policies" -o tippe_policies.csv
```

### Test with Limited Policies

Good for testing before running a full scrape:

```bash
python boarddocs_scraper.py --url "https://go.boarddocs.com/in/tippe/Board.nsf/Public?open&id=policies" --max 5
```

### Watch the Browser (Non-Headless Mode)

See what the scraper is doing in real-time:

```bash
python boarddocs_scraper.py --url "https://go.boarddocs.com/in/tippe/Board.nsf/Public?open&id=policies" --visible
```

### Verbose Logging

See detailed information about what's happening:

```bash
python boarddocs_scraper.py --url "https://go.boarddocs.com/in/tippe/Board.nsf/Public?open&id=policies" -v
```

## For Your Tippecanoe School Corporation

Your specific command:

```bash
python boarddocs_scraper.py --url "https://go.boarddocs.com/in/tippe/Board.nsf/Public?open&id=policies" -o tippecanoe_policies.csv
```

## What to Expect

1. **Chrome WebDriver Installation**: The first time you run it, it will download ChromeDriver (a tool to control Chrome). This is normal and only happens once.

2. **Browser Opens**: Chrome will open (unless you use headless mode, which is the default). You'll see it navigate to the policy page.

3. **Scraping Progress**: You'll see log messages showing which policies are being extracted.

4. **CSV Output**: When complete, you'll get a CSV file with all the policy data.

## Troubleshooting

### "Chrome not found" error

**Solution**: Install Google Chrome browser
- Mac: Download from https://www.google.com/chrome/
- Already installed? The scraper will find it automatically

### "ChromeDriver" errors

**Solution**: The scraper auto-downloads ChromeDriver, but if it fails:
```bash
pip install --upgrade webdriver-manager
```

### Scraper times out or hangs

**Solution**: The page might be slow to load. Try:
1. Run with `--visible` to see what's happening
2. Check your internet connection
3. Try again - sometimes BoardDocs sites are slow

### No policies extracted

**Solutions**:
1. Run with `-v` (verbose) to see detailed logs
2. Run with `--visible` to watch the browser
3. Make sure the URL is correct and ends with `?open&id=policies`
4. The BoardDocs site structure might be different - let me know and I can adjust the scraper

### "Selenium not installed" error

**Solution**:
```bash
pip install selenium webdriver-manager
```

## Command Reference

```bash
python boarddocs_scraper.py --url <URL> [OPTIONS]

Required:
  --url URL          BoardDocs policy page URL

Optional:
  -o, --output FILE  Output CSV filename (default: auto-generated)
  --max N            Limit to N policies (for testing)
  --visible          Show browser window (default is headless)
  -v, --verbose      Show detailed logging
```

## Next Steps

After you get your CSV file:
1. Open it in Excel, Google Sheets, or any spreadsheet program
2. Review the extracted data
3. The CSV will have these columns:
   - Book
   - Section
   - Title
   - Code
   - Status
   - Adopted
   - Number
   - Policy Wording

## Need Help?

If you encounter issues with this BoardDocs scraper:
1. Run with `-v --visible` to see what's happening
2. Check that your URL matches the BoardDocs format
3. Make sure you have Chrome installed
4. Try with `--max 1` to test with just one policy

The BoardDocs platform can vary slightly between districts, so if the scraper doesn't work perfectly for your district, let me know and I can adjust it!
