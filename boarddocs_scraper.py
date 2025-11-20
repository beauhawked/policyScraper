#!/usr/bin/env python3
"""
Custom scraper for BoardDocs policy websites

BoardDocs is a popular platform used by school districts.
This scraper handles the JavaScript-heavy BoardDocs interface.

Usage:
    python boarddocs_scraper.py --url https://go.boarddocs.com/state/district/Board.nsf/Public?open&id=policies
"""

import time
import logging
from typing import List, Optional
from urllib.parse import urljoin, urlparse
import re

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    from webdriver_manager.chrome import ChromeDriverManager
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

from bs4 import BeautifulSoup
from policy_scraper import Policy, PolicyScraper
import csv
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BoardDocsScraper(PolicyScraper):
    """
    Custom scraper for BoardDocs policy websites.

    BoardDocs sites use heavy JavaScript, so this scraper uses Selenium
    to render the page and extract policy information.
    """

    def __init__(self, base_url: str, headless: bool = True):
        super().__init__(base_url)
        self.headless = headless
        self.driver = None

    def init_driver(self):
        """Initialize Selenium WebDriver"""
        if not SELENIUM_AVAILABLE:
            raise ImportError(
                "Selenium is required for BoardDocs scraping. "
                "Install with: pip install selenium webdriver-manager"
            )

        logger.info("Initializing Chrome WebDriver...")

        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument(
            "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )

        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.set_page_load_timeout(30)
            logger.info("WebDriver initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {e}")
            raise

    def close_driver(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            logger.info("WebDriver closed")

    def wait_for_page_load(self, timeout=10):
        """Wait for page to finish loading"""
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            time.sleep(2)  # Extra buffer for dynamic content
        except TimeoutException:
            logger.warning("Page load timeout, continuing anyway")

    def extract_policies_from_boarddocs(self) -> List[Policy]:
        """
        Extract all policies from a BoardDocs page.

        BoardDocs typically displays policies in a table or list format.
        """
        policies = []

        try:
            logger.info(f"Loading BoardDocs page: {self.base_url}")
            self.driver.get(self.base_url)
            self.wait_for_page_load()

            # Click on "Policies" tab if it exists
            try:
                policies_tab = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Policies')]"))
                )
                policies_tab.click()
                logger.info("Clicked 'Policies' tab")
                time.sleep(3)
            except TimeoutException:
                logger.info("No 'Policies' tab found or already on policies page")

            # Get page source and parse with BeautifulSoup
            soup = BeautifulSoup(self.driver.page_source, 'lxml')

            # Look for policy tables or lists
            # BoardDocs often uses specific classes or table structures
            policy_elements = self._find_policy_elements(soup)

            if not policy_elements:
                logger.warning("No policy elements found with primary selectors, trying alternative methods")
                policy_elements = self._find_policy_elements_alternative(soup)

            logger.info(f"Found {len(policy_elements)} policy elements")

            for idx, element in enumerate(policy_elements, 1):
                policy = self._extract_policy_from_element(element, idx)
                if policy and (policy.title or policy.code):
                    policies.append(policy)
                    logger.info(f"Extracted policy {idx}: {policy.code} - {policy.title}")

        except Exception as e:
            logger.error(f"Error extracting policies from BoardDocs: {e}")
            logger.exception("Full traceback:")

        return policies

    def _find_policy_elements(self, soup: BeautifulSoup) -> List:
        """Find policy elements using common BoardDocs patterns"""
        elements = []

        # Try common BoardDocs selectors
        selectors = [
            'tr[data-policy-code]',  # Rows with policy codes
            'tr.policy-row',
            'div.policy-item',
            'tr[id^="policy"]',
            '.policy-list tr',
            'table.policies tr',
            'tbody tr',  # Generic table rows
        ]

        for selector in selectors:
            found = soup.select(selector)
            if found and len(found) > 1:  # More than just header
                logger.info(f"Found {len(found)} elements with selector: {selector}")
                elements = found
                break

        return elements

    def _find_policy_elements_alternative(self, soup: BeautifulSoup) -> List:
        """Alternative method to find policies using links and patterns"""
        elements = []

        # Look for links that might be policies
        all_links = soup.find_all('a', href=True)

        for link in all_links:
            href = link.get('href', '')
            text = link.get_text().strip()

            # BoardDocs policy links often contain patterns like:
            # - Policy codes (e.g., "1234", "ABC-123")
            # - "goto" in URL
            # - Specific policy identifiers
            if (re.match(r'^[\d\w-]+\s*-\s*.+', text) or  # "1234 - Policy Title"
                'policy' in href.lower() or
                'goto' in href.lower()):
                elements.append(link)

        return elements

    def _extract_policy_from_element(self, element, index: int) -> Optional[Policy]:
        """Extract policy data from a single element"""
        policy = Policy()

        try:
            # Get all text from the element
            text = element.get_text(separator='|').strip()
            parts = [p.strip() for p in text.split('|') if p.strip()]

            # Try to extract from table row structure
            cells = element.find_all(['td', 'th'])

            if len(cells) >= 2:
                # Common BoardDocs table structure:
                # Column 0: Code/Number
                # Column 1: Title
                # Column 2+: Status, Dates, etc.

                for idx, cell in enumerate(cells):
                    cell_text = cell.get_text().strip()

                    if idx == 0:
                        # First column usually has code/number
                        policy.code = cell_text
                        policy.number = cell_text
                    elif idx == 1:
                        # Second column usually has title
                        policy.title = cell_text
                    elif 'status' in cell.get('class', []) or idx == 2:
                        # Status column
                        if cell_text and cell_text.lower() in ['active', 'new', 'revised', 'draft']:
                            policy.status = cell_text
                    elif 'date' in cell.get('class', []) or 'adopted' in cell_text.lower():
                        # Date column
                        date_match = re.search(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', cell_text)
                        if date_match:
                            policy.adopted = date_match.group(0)

            # If no cells found, try to parse from text
            if not policy.code and not policy.title:
                # Try pattern: "CODE - TITLE"
                match = re.match(r'^([\d\w.-]+)\s*[-–—]\s*(.+)$', text.replace('|', ' '))
                if match:
                    policy.code = match.group(1).strip()
                    policy.number = policy.code
                    policy.title = match.group(2).strip()
                else:
                    # Fallback: use parts
                    if len(parts) >= 2:
                        policy.code = parts[0]
                        policy.number = parts[0]
                        policy.title = parts[1]
                    elif len(parts) == 1:
                        policy.title = parts[0]

            # Try to extract link to full policy
            link = element.find('a', href=True)
            if link:
                policy_url = urljoin(self.base_url, link['href'])

                # Try to fetch full policy content
                try:
                    logger.debug(f"Fetching policy details from: {policy_url}")
                    self.driver.get(policy_url)
                    self.wait_for_page_load(timeout=5)

                    policy_soup = BeautifulSoup(self.driver.page_source, 'lxml')

                    # Extract full policy text
                    content_selectors = [
                        '.policy-content',
                        '.policy-text',
                        '#policy-content',
                        'div.content',
                        'article',
                        'main',
                    ]

                    for selector in content_selectors:
                        content_elem = policy_soup.select_one(selector)
                        if content_elem:
                            policy.policy_wording = content_elem.get_text(separator='\n').strip()
                            break

                    # If no specific content area, get all paragraphs
                    if not policy.policy_wording:
                        paragraphs = policy_soup.find_all('p')
                        if paragraphs:
                            policy.policy_wording = '\n'.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])

                    # Go back to policy list
                    self.driver.back()
                    self.wait_for_page_load(timeout=5)

                except Exception as e:
                    logger.debug(f"Could not fetch policy details: {e}")

            # Set defaults
            if not policy.status:
                policy.status = "Active"

            return policy

        except Exception as e:
            logger.error(f"Error extracting policy from element {index}: {e}")
            return None

    def scrape(self, max_policies: Optional[int] = None) -> List[Policy]:
        """
        Main scraping method for BoardDocs sites.
        Uses Selenium to handle JavaScript.
        """
        try:
            self.init_driver()
            policies = self.extract_policies_from_boarddocs()

            if max_policies:
                policies = policies[:max_policies]

            self.policies = policies
            logger.info(f"Scraping complete. Found {len(policies)} policies")

            return policies

        finally:
            self.close_driver()

    def export_to_csv(self, filename: str = None) -> str:
        """Export scraped policies to CSV file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"boarddocs_policies_{timestamp}.csv"

        return super().export_to_csv(filename)


def scrape_boarddocs(url: str, output_file: str = None, max_policies: Optional[int] = None,
                     headless: bool = True) -> str:
    """
    Convenience function to scrape BoardDocs policies

    Args:
        url: BoardDocs policy page URL
        output_file: Optional output filename
        max_policies: Optional limit on policies to scrape
        headless: Run browser in headless mode (default True)

    Returns:
        Path to CSV file
    """
    scraper = BoardDocsScraper(url, headless=headless)
    scraper.scrape(max_policies=max_policies)
    return scraper.export_to_csv(output_file)


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Scrape policies from BoardDocs websites')
    parser.add_argument('--url', required=True, help='BoardDocs policy page URL')
    parser.add_argument('-o', '--output', help='Output CSV filename')
    parser.add_argument('--max', type=int, help='Maximum number of policies to scrape')
    parser.add_argument('--visible', action='store_true', help='Show browser (not headless)')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose logging')

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    logger.info(f"Starting BoardDocs scraper for: {args.url}")

    try:
        csv_file = scrape_boarddocs(
            url=args.url,
            output_file=args.output,
            max_policies=args.max,
            headless=not args.visible
        )
        print(f"\n✓ Success! Policies exported to: {csv_file}")
        print(f"✓ Full path: {csv_file}")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        logger.exception("Scraping failed")
        exit(1)
