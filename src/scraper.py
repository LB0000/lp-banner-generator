"""
LP scraper using Playwright
"""

import logging
from pathlib import Path
from typing import Optional
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup

from .schema import LPData
from .utils import get_run_dir, ensure_dir

logger = logging.getLogger(__name__)


class LPScraper:
    """Scrapes landing pages and extracts content"""

    def __init__(self, timeout: int = 30000):
        """
        Initialize scraper

        Args:
            timeout: Page load timeout in milliseconds
        """
        self.timeout = timeout

    def scrape(self, url: str, run_id: str) -> LPData:
        """
        Scrape landing page and extract data

        Args:
            url: LP URL to scrape
            run_id: Run ID for file organization

        Returns:
            LPData object with extracted content

        Raises:
            Exception: If scraping fails
        """
        logger.info(f"Starting LP scrape: {url}")

        # Setup directories
        run_dir = get_run_dir(run_id)
        lp_dir = ensure_dir(run_dir / "lp")
        screenshot_path = lp_dir / "screenshot.png"

        try:
            with sync_playwright() as p:
                # Launch browser
                browser = p.chromium.launch(headless=True)
                context = browser.new_context(
                    viewport={"width": 1080, "height": 1920},
                    user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
                )
                page = context.new_page()

                # Navigate to page
                logger.info(f"Loading page: {url}")
                response = page.goto(url, timeout=self.timeout, wait_until="networkidle")

                if not response or response.status >= 400:
                    raise Exception(f"Failed to load page: HTTP {response.status if response else 'No response'}")

                # Wait a bit for any dynamic content
                page.wait_for_timeout(2000)

                # Take screenshot
                logger.info(f"Taking screenshot: {screenshot_path}")
                page.screenshot(path=str(screenshot_path), full_page=False)

                # Get HTML content
                html_content = page.content()

                # Save HTML
                html_path = lp_dir / "page.html"
                html_path.write_text(html_content, encoding="utf-8")
                logger.info(f"Saved HTML: {html_path}")

                # Close browser
                browser.close()

            # Extract data from HTML
            lp_data = self._extract_data(html_content, url, str(screenshot_path))

            logger.info(f"LP scrape completed: {url}")
            return lp_data

        except PlaywrightTimeout as e:
            logger.error(f"Timeout loading page: {url}")
            raise Exception(f"Page load timeout: {url}") from e

        except Exception as e:
            logger.error(f"Error scraping LP: {str(e)}")
            raise

    def _extract_data(self, html: str, url: str, screenshot_path: str) -> LPData:
        """
        Extract structured data from HTML

        Args:
            html: HTML content
            url: Original URL
            screenshot_path: Path to screenshot

        Returns:
            LPData object
        """
        soup = BeautifulSoup(html, "lxml")

        # Extract title
        title = ""
        title_tag = soup.find("title")
        if title_tag:
            title = title_tag.get_text(strip=True)

        # Extract meta description
        description = ""
        meta_desc = soup.find("meta", attrs={"name": "description"})
        if not meta_desc:
            meta_desc = soup.find("meta", attrs={"property": "og:description"})
        if meta_desc and meta_desc.get("content"):
            description = meta_desc["content"].strip()

        # Extract headings (h1, h2, h3)
        headings = []
        for tag in soup.find_all(["h1", "h2", "h3"]):
            text = tag.get_text(strip=True)
            if text and len(text) > 3:  # Filter out very short headings
                headings.append(text)

        # Extract CTA candidates (buttons, links with action words)
        cta_candidates = []
        cta_patterns = ["申込", "登録", "購入", "詳細", "資料", "問い合わせ", "無料", "今すぐ", "クリック", "ダウンロード"]

        for tag in soup.find_all(["button", "a"]):
            text = tag.get_text(strip=True)
            if text and any(pattern in text for pattern in cta_patterns):
                if text not in cta_candidates and len(text) <= 30:
                    cta_candidates.append(text)

        # Extract keywords from meta tags
        keywords = []
        meta_keywords = soup.find("meta", attrs={"name": "keywords"})
        if meta_keywords and meta_keywords.get("content"):
            keywords = [k.strip() for k in meta_keywords["content"].split(",")]

        # Extract important text content for keywords if meta keywords not found
        if not keywords:
            # Get all paragraph text
            paragraphs = [p.get_text(strip=True) for p in soup.find_all("p")]
            # Simple keyword extraction: get first few meaningful paragraphs
            keywords = [p[:50] for p in paragraphs[:3] if len(p) > 20]

        return LPData(
            url=url,
            title=title or "No title found",
            description=description or "No description found",
            headings=headings[:10],  # Limit to top 10
            cta_candidates=cta_candidates[:5],  # Limit to top 5
            keywords=keywords[:10],  # Limit to top 10
            screenshot_path=screenshot_path
        )


def scrape_lp(url: str, run_id: str, timeout: int = 30000) -> LPData:
    """
    Convenience function to scrape LP

    Args:
        url: LP URL
        run_id: Run ID
        timeout: Timeout in milliseconds

    Returns:
        LPData object
    """
    scraper = LPScraper(timeout=timeout)
    return scraper.scrape(url, run_id)
