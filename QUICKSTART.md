# Quick Start Guide

Get started scraping school board policies in 3 easy steps!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Run the Scraper

### Option A: Interactive Mode (Recommended for First Time)

```bash
python cli.py
```

Follow the prompts to:
1. Enter your school district's policy website URL
2. Choose scraping mode
3. Name your output file
4. Start scraping!

### Option B: Direct Command

```bash
python cli.py --url https://your-district.com/policies
```

## Step 3: Check Your Results

The scraper will create a CSV file (e.g., `school_policies.csv`) with all the extracted policies.

Open it in:
- Excel
- Google Sheets
- Any CSV viewer

## Example URLs to Try

Here are some example formats of school board policy websites:

```bash
# Example 1: BoardDocs-based sites
python cli.py --url https://go.boarddocs.com/[state]/[district]/Board.nsf/Public

# Example 2: Direct policy pages
python cli.py --url https://www.district.org/policies

# Example 3: Single-page policy lists
python cli.py --url https://www.district.org/policy-manual --single-page
```

## Common Issues & Solutions

### "No policies found"
- Try the other scraping mode (add `--single-page` or remove it)
- Verify the URL is correct and publicly accessible
- The website might need a custom scraper (see README.md)

### Need help?
- See the full README.md for detailed instructions
- Check example_usage.py for code examples
- Review the troubleshooting section in README.md

## Next Steps

- **Customize**: Copy `custom_scraper_template.py` to create a scraper tailored to your district
- **Automate**: Use the Python API in your own scripts (see `example_usage.py`)
- **Schedule**: Set up automated scraping with cron jobs or Task Scheduler

---

For complete documentation, see [README.md](README.md)
