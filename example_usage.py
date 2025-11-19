#!/usr/bin/env python3
"""
Example usage of the School Board Policy Scraper

This file demonstrates different ways to use the scraper programmatically.
"""

from policy_scraper import PolicyScraper, scrape_policies
import logging

# Enable verbose logging to see what's happening
logging.basicConfig(level=logging.INFO)


def example_1_simple_scraping():
    """Example 1: Simple scraping with the convenience function"""
    print("\n=== Example 1: Simple Scraping ===\n")

    url = "https://example-district.com/policies"

    # The simplest way to scrape policies
    csv_file = scrape_policies(url)
    print(f"Policies saved to: {csv_file}")


def example_2_custom_options():
    """Example 2: Scraping with custom options"""
    print("\n=== Example 2: Custom Options ===\n")

    url = "https://example-district.com/policies"

    # Scrape with custom settings
    csv_file = scrape_policies(
        url=url,
        output_file="my_policies.csv",
        single_page=True,  # Use if all policies are on one page
        max_policies=10    # Limit to 10 policies for testing
    )
    print(f"Policies saved to: {csv_file}")


def example_3_using_scraper_class():
    """Example 3: Using the PolicyScraper class directly for more control"""
    print("\n=== Example 3: Using PolicyScraper Class ===\n")

    url = "https://example-district.com/policies"

    # Create scraper instance
    scraper = PolicyScraper(url)

    # Scrape policies
    policies = scraper.scrape(max_policies=5)

    # Print results
    print(f"\nFound {len(policies)} policies:")
    for i, policy in enumerate(policies, 1):
        print(f"\n{i}. {policy.title or 'Untitled'}")
        print(f"   Code: {policy.code}")
        print(f"   Status: {policy.status}")
        if policy.policy_wording:
            preview = policy.policy_wording[:100] + "..." if len(policy.policy_wording) > 100 else policy.policy_wording
            print(f"   Preview: {preview}")

    # Export to CSV
    csv_file = scraper.export_to_csv("example3_policies.csv")
    print(f"\nExported to: {csv_file}")


def example_4_single_page_mode():
    """Example 4: Scraping when all policies are on a single page"""
    print("\n=== Example 4: Single Page Mode ===\n")

    url = "https://example-district.com/all-policies"

    scraper = PolicyScraper(url)

    # Use single-page scraping method
    policies = scraper.scrape_single_page()

    print(f"Found {len(policies)} policies")

    # Export to CSV
    csv_file = scraper.export_to_csv("single_page_policies.csv")
    print(f"Exported to: {csv_file}")


def example_5_error_handling():
    """Example 5: Proper error handling"""
    print("\n=== Example 5: Error Handling ===\n")

    url = "https://example-district.com/policies"

    try:
        scraper = PolicyScraper(url)
        policies = scraper.scrape()

        if not policies:
            print("Warning: No policies found!")
            print("Possible reasons:")
            print("  - The URL might be incorrect")
            print("  - The website structure might not match the default patterns")
            print("  - Try using single-page mode")
            print("  - Consider creating a custom scraper")
        else:
            csv_file = scraper.export_to_csv()
            print(f"Success! Exported {len(policies)} policies to {csv_file}")

    except Exception as e:
        print(f"Error occurred: {e}")
        logging.exception("Detailed error information:")


def example_6_accessing_policy_data():
    """Example 6: Working with scraped policy data"""
    print("\n=== Example 6: Accessing Policy Data ===\n")

    url = "https://example-district.com/policies"

    scraper = PolicyScraper(url)
    policies = scraper.scrape(max_policies=3)

    # Access individual policy fields
    for policy in policies:
        print(f"\nPolicy Details:")
        print(f"  Book: {policy.book}")
        print(f"  Section: {policy.section}")
        print(f"  Title: {policy.title}")
        print(f"  Code: {policy.code}")
        print(f"  Status: {policy.status}")
        print(f"  Adopted: {policy.adopted}")
        print(f"  Number: {policy.number}")

        # Convert to dictionary
        policy_dict = policy.to_dict()
        print(f"\n  As dictionary: {policy_dict}")


if __name__ == '__main__':
    print("School Board Policy Scraper - Usage Examples")
    print("=" * 60)

    # Uncomment the examples you want to run:

    # example_1_simple_scraping()
    # example_2_custom_options()
    # example_3_using_scraper_class()
    # example_4_single_page_mode()
    # example_5_error_handling()
    # example_6_accessing_policy_data()

    print("\n" + "=" * 60)
    print("To run these examples:")
    print("1. Replace the URLs with your actual school district's URL")
    print("2. Uncomment the example functions above")
    print("3. Run: python example_usage.py")
    print("=" * 60 + "\n")
