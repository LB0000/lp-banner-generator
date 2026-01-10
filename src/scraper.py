"""
LP scraper using Playwright with AI-enhanced extraction
"""

import logging
from pathlib import Path
from typing import Optional
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup

from .schema import LPData
from .utils import get_run_dir, ensure_dir
from .vision_analyzer import VisionAnalyzer
from .semantic_analyzer import SemanticAnalyzer

logger = logging.getLogger(__name__)


class LPScraper:
    """Scrapes landing pages and extracts content with AI enhancement"""

    def __init__(self, timeout: int = 30000, use_ai_analysis: bool = True):
        """
        Initialize scraper
        
        Args:
            timeout: Page load timeout in milliseconds
            use_ai_analysis: Whether to use AI Vision and Semantic analysis (default: True)
        """
        self.timeout = timeout
        self.use_ai_analysis = use_ai_analysis
        
        # Initialize AI analyzers if enabled
        if self.use_ai_analysis:
            try:
                self.vision_analyzer = VisionAnalyzer()
                self.semantic_analyzer = SemanticAnalyzer()
                logger.info("AI analyzers initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize AI analyzers: {e}. Continuing without AI analysis.")
                self.use_ai_analysis = False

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
            
            # === Phase 3 & 4: AI Analysis Integration ===
            if self.use_ai_analysis:
                logger.info("Running AI analysis...")
                
                # Vision analysis (brand colors, design style, industry from screenshot)
                try:
                    vision_result = self.vision_analyzer.analyze_screenshot(str(screenshot_path))
                    lp_data.brand_colors = vision_result.get("brand_colors", [])
                    lp_data.design_style = vision_result.get("design_style")
                    # Prefer vision-detected industry if HTML didn't find one
                    if not lp_data.industry or lp_data.industry == "Other":
                        lp_data.industry = vision_result.get("industry", "Other")
                    logger.info(f"Vision analysis: colors={len(lp_data.brand_colors)}, style={lp_data.design_style}")
                except Exception as e:
                    logger.warning(f"Vision analysis failed: {e}")
                
                # Semantic analysis (summary, persona, competitive advantage)
                try:
                    # Extract body text for semantic analysis
                    soup = BeautifulSoup(html_content, "lxml")
                    body_text = soup.get_text(separator=" ", strip=True)[:2000]  # First 2000 chars
                    
                    semantic_result = self.semantic_analyzer.analyze_lp_content(
                        title=lp_data.title,
                        description=lp_data.description,
                        headings=lp_data.headings,
                        body_text=body_text
                    )
                    lp_data.lp_summary = semantic_result.get("lp_summary")
                    lp_data.target_persona = semantic_result.get("target_persona")
                    lp_data.competitive_advantage = semantic_result.get("competitive_advantage")
                    logger.info(f"Semantic analysis: persona={lp_data.target_persona}")
                except Exception as e:
                    logger.warning(f"Semantic analysis failed: {e}")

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
        
        # === Phase 2 Enhancement: Advanced extraction ===
        
        # Extract price information and tier
        price_tier = self._extract_price_tier(soup)
        
        # Extract social proof
        social_proof = self._extract_social_proof(soup)
        
        # Extract urgency elements
        urgency_elements = self._extract_urgency_elements(soup)
        
        # Estimate industry from keywords
        industry_estimate = self._estimate_industry_from_html(soup, title, description, headings)
        
        return LPData(
            url=url,
            title=title or "No title found",
            description=description or "No description found",
            headings=headings[:10],  # Limit to top 10
            cta_candidates=cta_candidates[:5],  # Limit to top 5
            keywords=keywords[:10],  # Limit to top 10
            screenshot_path=screenshot_path,
            # Enhanced fields
            price_tier=price_tier,
            social_proof=social_proof,
            urgency_elements=urgency_elements,
            industry=industry_estimate
        )
    
    def _extract_price_tier(self, soup) -> Optional[str]:
        """
        Extract and categorize price information
        
        Returns:
            "high" (>1M JPY), "mid" (100K-1M), "low" (<100K), "free", or None
        """
        import re
        
        # Get all text content
        text = soup.get_text()
        
        # Check for free keywords
        free_keywords = ["無料", "フリー", "free", "0円", "タダ"]
        if any(keyword in text for keyword in free_keywords):
            return "free"
        
        # Find price patterns (JPY)
        price_patterns = [
            r'¥([\d,]+)',           # ¥1,000,000
            r'(\d+)円',             # 1000000円
            r'(\d+)万円',           # 100万円
            r'価格[：:]\s*(\d+)',   # 価格: 1000000
        ]
        
        prices = []
        for pattern in price_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                # Remove commas and convert
                price_str = match.replace(',', '').replace('万', '0000')
                try:
                    price = int(price_str)
                    prices.append(price)
                except:
                    continue
        
        if not prices:
            return None
        
        # Use highest price found
        max_price = max(prices)
        
        if max_price >= 1000000:  # 1M以上
            return "high"
        elif max_price >= 100000:  # 100K-1M
            return "mid"
        else:  # <100K
            return "low"
    
    def _extract_social_proof(self, soup) -> Dict[str, str]:
        """
        Extract social proof elements
        
        Returns:
            Dictionary with users_count, satisfaction_rate, achievements, etc.
        """
        import re
        
        text = soup.get_text()
        social_proof = {}
        
        # User count patterns
        user_patterns = [
            r'(\d+[,\d]*)(?:万)?(?:人|名|社|件)(?:以上)?(?:が|の)?(?:利用|導入|採用|契約)',
            r'(?:利用者|ユーザー)(?:数)?[：:]\s*(\d+[,\d]*)(?:万)?(?:人|名)',
            r'(\d+[,\d]*)(?:万)?(?:ダウンロード|DL)',
        ]
        
        for pattern in user_patterns:
            match = re.search(pattern, text)
            if match:
                count = match.group(1).replace(',', '')
                if '万' in match.group(0):
                    count += '万'
                social_proof['users_count'] = f"{count}人"
                break
        
        # Satisfaction rate patterns
        satisfaction_patterns = [
            r'満足度[：:]\s*(\d+)%',
            r'(\d+)%(?:が|の)(?:満足|高評価)',
            r'評価[：:]\s*(\d+(?:\.\d+)?)/5',
        ]
        
        for pattern in satisfaction_patterns:
            match = re.search(pattern, text)
            if match:
                social_proof['satisfaction_rate'] = match.group(1)
                break
        
        # Achievement patterns
        achievement_patterns = [
            r'(No\.1|ナンバーワン|№1|第1位)',
            r'(実績\d+[,\d]*(?:万)?(?:件|社))',
            r'(導入実績\d+[,\d]*(?:万)?(?:件|社))',
        ]
        
        for pattern in achievement_patterns:
            match = re.search(pattern, text)
            if match:
                social_proof['achievement'] = match.group(1)
                break
        
        return social_proof
    
    def _extract_urgency_elements(self, soup) -> List[str]:
        """
        Extract urgency and scarcity elements
        
        Returns:
            List of urgency keywords found
        """
        urgency_keywords = [
            "期間限定", "限定", "今だけ", "本日限り", "先着",
            "残りわずか", "在庫わずか", "売り切れ次第終了",
            "締切", "まで", "キャンペーン中", "特別価格",
            "今なら", "お急ぎください", "急げ", "ラストチャンス"
        ]
        
        text = soup.get_text()
        found_keywords = []
        
        for keyword in urgency_keywords:
            if keyword in text:
                found_keywords.append(keyword)
        
        return found_keywords[:5]  # Limit to top 5
    
    def _estimate_industry_from_html(
        self,
        soup,
        title: str,
        description: str,
        headings: List[str]
    ) -> Optional[str]:
        """
        Estimate industry category from HTML content
        
        Returns:
            Industry category or None
        """
        # Combine title, description, and headings for analysis
        combined_text = f"{title} {description} {' '.join(headings[:5])}".lower()
        
        # Industry keyword mappings
        industry_keywords = {
            "Tech/SaaS": [
                "saas", "クラウド", "ソフトウェア", "api", "自動化",
                "ai", "機械学習", "データ分析", "アプリ", "システム",
                "it", "dx", "デジタル", "開発", "エンジニア"
            ],
            "E-commerce": [
                "通販", "ec", "ショップ", "購入", "カート",
                "配送", "送料", "商品", "販売", "買い物",
                "オンラインストア", "通信販売"
            ],
            "Finance": [
                "金融", "投資", "保険", "ローン", "クレジット",
                "資産運用", "融資", "口座", "銀行", "証券",
                "fx", "株", "仮想通貨", "暗号資産"
            ],
            "Health": [
                "健康", "医療", "病院", "クリニック", "診療",
                "フィットネス", "ダイエット", "サプリ", "栄養",
                "ヘルスケア", "ウェルネス", "ジム"
            ],
            "Luxury": [
                "高級", "ラグジュアリー", "プレミアム", "限定",
                "VIP", "特別", "一流", "最高級", "贅沢"
            ],
            "Education": [
                "教育", "学習", "スクール", "講座", "セミナー",
                "研修", "トレーニング", "eラーニング", "オンライン学習",
                "資格", "受験", "塾"
            ],
            "Real Estate": [
                "不動産", "物件", "賃貸", "マンション", "一戸建て",
                "土地", "住宅", "投資用", "売買", "仲介"
            ]
        }
        
        # Count matches for each industry
        industry_scores = {}
        for industry, keywords in industry_keywords.items():
            score = sum(1 for keyword in keywords if keyword in combined_text)
            if score > 0:
                industry_scores[industry] = score
        
        # Return industry with highest score
        if industry_scores:
            return max(industry_scores, key=industry_scores.get)
        
        return "Other"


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
