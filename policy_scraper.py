"""
School Board Policy Scraper
Scrapes publicly available school board policies from district websites
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import csv
import logging
from datetime import datetime
import re
from urllib.parse import urljoin, urlparse

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Policy:
    """Represents a single school board policy"""

    def __init__(self):
        self.book = ""
        self.section = ""
        self.title = ""
        self.code = ""
        self.status = ""
        self.adopted = ""
        self.number = ""
        self.policy_wording = ""

    def to_dict(self) -> Dict[str, str]:
        """Convert policy to dictionary"""
        return {
            'Book': self.book,
            'Section': self.section,
            'Title': self.title,
            'Code': self.code,
            'Status': self.status,
            'Adopted': self.adopted,
            'Number': self.number,
            'Policy Wording': self.policy_wording
        }

    def __repr__(self):
        return f"Policy(code={self.code}, title={self.title})"


class PolicyScraper:
    """Main scraper class for extracting school board policies"""

    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.policies: List[Policy] = []

    def fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch and parse a webpage"""
        try:
            logger.info(f"Fetching: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'lxml')
        except requests.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            return None

    def extract_policy_links(self, soup: BeautifulSoup) -> List[str]:
        """
        Extract policy links from the main page.
        This method attempts to find links that likely point to policies.
        """
        links = []

        # Look for common patterns in policy websites
        # This is a generic approach - may need customization per district
        for link in soup.find_all('a', href=True):
            href = link['href']
            text = link.get_text().strip()

            # Common patterns for policy links
            if any(keyword in href.lower() for keyword in ['policy', 'policies', 'pdf', 'doc']):
                full_url = urljoin(self.base_url, href)
                links.append(full_url)
            elif any(keyword in text.lower() for keyword in ['policy', 'section', 'code']):
                full_url = urljoin(self.base_url, href)
                links.append(full_url)

        # Remove duplicates while preserving order
        unique_links = list(dict.fromkeys(links))
        logger.info(f"Found {len(unique_links)} potential policy links")
        return unique_links

    def extract_policy_from_page(self, url: str, soup: BeautifulSoup) -> Optional[Policy]:
        """
        Extract policy information from a single policy page.
        This is a generic extractor - may need customization.
        """
        policy = Policy()

        try:
            # Try to extract title
            title_selectors = ['h1', 'h2', '.title', '.policy-title', '#title']
            for selector in title_selectors:
                title_elem = soup.select_one(selector)
                if title_elem:
                    policy.title = title_elem.get_text().strip()
                    break

            # Try to extract policy code/number
            # Look for patterns like "Policy 1234" or "Code: ABC-123"
            text_content = soup.get_text()
            code_patterns = [
                r'Policy\s+#?(\d+[\w-]*)',
                r'Code\s*:?\s*([A-Z0-9-]+)',
                r'Number\s*:?\s*([A-Z0-9-]+)',
            ]
            for pattern in code_patterns:
                match = re.search(pattern, text_content, re.IGNORECASE)
                if match:
                    policy.code = match.group(1)
                    policy.number = match.group(1)
                    break

            # Extract main content/policy wording
            content_selectors = [
                '.policy-content',
                '.content',
                'article',
                '.main-content',
                '#content'
            ]
            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    policy.policy_wording = content_elem.get_text(separator='\n').strip()
                    break

            # If no specific content area found, get all paragraphs
            if not policy.policy_wording:
                paragraphs = soup.find_all('p')
                policy.policy_wording = '\n'.join([p.get_text().strip() for p in paragraphs])

            # Try to find adoption date
            date_pattern = r'Adopted\s*:?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})'
            date_match = re.search(date_pattern, text_content, re.IGNORECASE)
            if date_match:
                policy.adopted = date_match.group(1)

            # Try to find status
            status_pattern = r'Status\s*:?\s*(\w+)'
            status_match = re.search(status_pattern, text_content, re.IGNORECASE)
            if status_match:
                policy.status = status_match.group(1)
            else:
                policy.status = "Active"  # Default assumption

            # Extract section/book from breadcrumbs or navigation
            breadcrumb = soup.select_one('.breadcrumb, .breadcrumbs, nav')
            if breadcrumb:
                crumbs = breadcrumb.get_text().strip()
                parts = [p.strip() for p in crumbs.split('>') if p.strip()]
                if len(parts) >= 2:
                    policy.book = parts[0] if len(parts) > 0 else ""
                    policy.section = parts[1] if len(parts) > 1 else ""

            return policy if policy.title or policy.policy_wording else None

        except Exception as e:
            logger.error(f"Error extracting policy from {url}: {e}")
            return None

    def scrape(self, max_policies: Optional[int] = None) -> List[Policy]:
        """
        Main scraping method.
        Fetches the base URL and extracts all policies.
        """
        logger.info(f"Starting scrape of {self.base_url}")

        # Fetch main page
        main_soup = self.fetch_page(self.base_url)
        if not main_soup:
            logger.error("Failed to fetch main page")
            return []

        # Extract policy links
        policy_links = self.extract_policy_links(main_soup)

        if max_policies:
            policy_links = policy_links[:max_policies]

        # Scrape each policy
        for idx, link in enumerate(policy_links, 1):
            logger.info(f"Processing policy {idx}/{len(policy_links)}: {link}")

            policy_soup = self.fetch_page(link)
            if policy_soup:
                policy = self.extract_policy_from_page(link, policy_soup)
                if policy:
                    self.policies.append(policy)
                    logger.info(f"Extracted: {policy}")

        logger.info(f"Scraping complete. Found {len(self.policies)} policies")
        return self.policies

    def scrape_single_page(self) -> List[Policy]:
        """
        Alternative scraping method for websites where all policies are on one page
        (e.g., a table or list of policies)
        """
        logger.info(f"Scraping single page: {self.base_url}")

        soup = self.fetch_page(self.base_url)
        if not soup:
            return []

        # Look for tables containing policies
        tables = soup.find_all('table')
        for table in tables:
            headers = [th.get_text().strip().lower() for th in table.find_all('th')]

            # Check if this looks like a policy table
            if any(keyword in ' '.join(headers) for keyword in ['policy', 'code', 'title']):
                rows = table.find_all('tr')[1:]  # Skip header row

                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        policy = Policy()

                        # Map cells to fields based on headers
                        for idx, cell in enumerate(cells):
                            text = cell.get_text().strip()
                            if idx < len(headers):
                                header = headers[idx]

                                if 'code' in header or 'number' in header:
                                    policy.code = text
                                    policy.number = text
                                elif 'title' in header:
                                    policy.title = text
                                elif 'book' in header:
                                    policy.book = text
                                elif 'section' in header:
                                    policy.section = text
                                elif 'status' in header:
                                    policy.status = text
                                elif 'adopted' in header or 'date' in header:
                                    policy.adopted = text
                                elif 'policy' in header or 'wording' in header:
                                    policy.policy_wording = text

                        # Try to extract full policy text from links in the row
                        link = row.find('a', href=True)
                        if link and not policy.policy_wording:
                            policy_url = urljoin(self.base_url, link['href'])
                            policy_soup = self.fetch_page(policy_url)
                            if policy_soup:
                                full_policy = self.extract_policy_from_page(policy_url, policy_soup)
                                if full_policy and full_policy.policy_wording:
                                    policy.policy_wording = full_policy.policy_wording

                        if policy.title or policy.code:
                            self.policies.append(policy)

        logger.info(f"Single page scraping complete. Found {len(self.policies)} policies")
        return self.policies

    def export_to_csv(self, filename: str = None) -> str:
        """Export scraped policies to CSV file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"school_policies_{timestamp}.csv"

        if not self.policies:
            logger.warning("No policies to export")
            return filename

        fieldnames = ['Book', 'Section', 'Title', 'Code', 'Status', 'Adopted', 'Number', 'Policy Wording']

        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for policy in self.policies:
                    writer.writerow(policy.to_dict())

            logger.info(f"Exported {len(self.policies)} policies to {filename}")
            return filename
        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            raise


def scrape_policies(url: str, output_file: str = None, single_page: bool = False,
                   max_policies: Optional[int] = None) -> str:
    """
    Convenience function to scrape policies and export to CSV

    Args:
        url: The URL of the school district's policy website
        output_file: Optional custom output filename
        single_page: If True, assumes all policies are on a single page
        max_policies: Optional limit on number of policies to scrape

    Returns:
        Path to the generated CSV file
    """
    scraper = PolicyScraper(url)

    if single_page:
        scraper.scrape_single_page()
    else:
        scraper.scrape(max_policies=max_policies)

    return scraper.export_to_csv(output_file)
