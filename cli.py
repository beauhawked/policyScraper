#!/usr/bin/env python3
"""
Command-line interface for School Board Policy Scraper
"""

import argparse
import sys
import os
from policy_scraper import scrape_policies, PolicyScraper
import logging

logger = logging.getLogger(__name__)


def interactive_mode():
    """Run scraper in interactive mode with prompts"""
    print("\n" + "="*60)
    print("School Board Policy Scraper")
    print("="*60 + "\n")

    # Get URL from user
    url = input("Enter the URL of the school board policy website: ").strip()

    if not url:
        print("Error: URL is required")
        sys.exit(1)

    if not url.startswith(('http://', 'https://')):
        print("Warning: URL should start with http:// or https://")
        add_https = input("Add https:// automatically? (y/n): ").strip().lower()
        if add_https == 'y':
            url = 'https://' + url
        else:
            print("Error: Invalid URL")
            sys.exit(1)

    # Ask about scraping mode
    print("\nScraping Mode:")
    print("1. Multi-page (policies are on separate pages)")
    print("2. Single-page (all policies listed on one page)")

    mode = input("Select mode (1 or 2) [default: 1]: ").strip()
    single_page = (mode == '2')

    # Ask about output filename
    default_name = "school_policies.csv"
    output = input(f"\nOutput filename [default: {default_name}]: ").strip()
    output_file = output if output else default_name

    # Ask about maximum policies (for testing)
    max_input = input("\nMaximum number of policies to scrape (leave empty for all): ").strip()
    max_policies = int(max_input) if max_input.isdigit() else None

    # Confirmation
    print("\n" + "-"*60)
    print("Configuration:")
    print(f"  URL: {url}")
    print(f"  Mode: {'Single-page' if single_page else 'Multi-page'}")
    print(f"  Output: {output_file}")
    print(f"  Max policies: {max_policies if max_policies else 'All'}")
    print("-"*60 + "\n")

    confirm = input("Start scraping? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Cancelled.")
        sys.exit(0)

    # Run scraper
    print("\nStarting scraper...\n")
    try:
        result_file = scrape_policies(
            url=url,
            output_file=output_file,
            single_page=single_page,
            max_policies=max_policies
        )
        print(f"\n✓ Success! Policies exported to: {result_file}")
        print(f"✓ File location: {os.path.abspath(result_file)}")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        logger.exception("Scraping failed")
        sys.exit(1)


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Scrape school board policies from district websites',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python cli.py

  # Direct mode with URL
  python cli.py --url https://example.com/policies

  # Single-page mode with custom output
  python cli.py --url https://example.com/policies --single-page -o policies.csv

  # Limit scraping for testing
  python cli.py --url https://example.com/policies --max 10
        """
    )

    parser.add_argument(
        '--url',
        type=str,
        help='URL of the school board policy website'
    )

    parser.add_argument(
        '-o', '--output',
        type=str,
        help='Output CSV filename (default: auto-generated with timestamp)'
    )

    parser.add_argument(
        '--single-page',
        action='store_true',
        help='Use single-page scraping mode (all policies on one page)'
    )

    parser.add_argument(
        '--max',
        type=int,
        help='Maximum number of policies to scrape (useful for testing)'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    parser.add_argument(
        '-q', '--quiet',
        action='store_true',
        help='Suppress output except errors'
    )

    args = parser.parse_args()

    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    elif args.quiet:
        logging.getLogger().setLevel(logging.ERROR)

    # If no URL provided, run interactive mode
    if not args.url:
        interactive_mode()
        return

    # Direct mode with URL argument
    print(f"Scraping policies from: {args.url}")

    try:
        result_file = scrape_policies(
            url=args.url,
            output_file=args.output,
            single_page=args.single_page,
            max_policies=args.max
        )
        print(f"\n✓ Success! Policies exported to: {result_file}")
        print(f"✓ Full path: {os.path.abspath(result_file)}")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        logger.exception("Scraping failed")
        sys.exit(1)


if __name__ == '__main__':
    main()
