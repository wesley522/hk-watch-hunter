"""
HK Watch Hunter - Web Crawler / Scraper Agent
Handles data ingestion from all configured watch sources.
"""

import asyncio
import json
import hashlib
import logging
from datetime import datetime
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, asdict

import httpx
from bs4 import BeautifulSoup

from agents.crawler.sources import get_active_sources, WatchSource, SourceType, SellerType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("crawler")

# Currency conversion rates (approximate, updated periodically)
USD_TO_HKD = 7.8

@dataclass
class ScrapedWatch:
    """Standardized watch listing from any source."""
    source: str
    brand: str
    model: Optional[str]
    reference: Optional[str]
    price_hkd: Optional[int]
    price_usd: Optional[int]
    condition: Optional[str]
    box_papers: Optional[bool]
    location: Optional[str]
    seller_type: str
    seller_name: Optional[str]
    seller_verified: bool
    photos: List[str]
    listing_url: str
    external_id: Optional[str]
    description: Optional[str]
    year: Optional[int]
    material: Optional[str]
    diameter_mm: Optional[float]
    dial_color: Optional[str]
    movement: Optional[str]
    bracelet: Optional[str]
    limited_edition: bool
    payment_methods: List[str]
    district: Optional[str]
    meets_in_person: bool
    scraped_at: str
    raw_data: Dict[str, Any]
    
    def to_db_dict(self) -> dict:
        d = asdict(self)
        d["scraped_at"] = datetime.fromisoformat(self.scraped_at.replace("Z", "+00:00"))
        return d
    
    def compute_fingerprint(self) -> str:
        """Generate a fingerprint for deduplication."""
        key = f"{self.brand}|{self.reference or ''}|{self.price_hkd or 0}|{self.condition or ''}|{self.year or ''}"
        return hashlib.sha256(key.encode()).hexdigest()[:16]


class BaseScraper:
    """Base class for all scrapers."""
    
    def __init__(self, source: WatchSource):
        self.source = source
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9,zh-HK;q=0.8,zh;q=0.7",
            },
            follow_redirects=True,
        )
    
    async def close(self):
        await self.client.aclose()
    
    async def fetch(self, url: str) -> Optional[str]:
        try:
            resp = await self.client.get(url)
            if resp.status_code == 200:
                return resp.text
            logger.warning(f"[{self.source.id}] HTTP {resp.status_code} for {url}")
            return None
        except Exception as e:
            logger.error(f"[{self.source.id}] Error fetching {url}: {e}")
            return None
    
    async def scrape(self) -> List[ScrapedWatch]:
        raise NotImplementedError


class Chrono24Scraper(BaseScraper):
    """Scraper for Chrono24 (global + HK localized)."""
    
    async def scrape(self) -> List[ScrapedWatch]:
        watches = []
        # Chrono24 search URLs for HK sellers
        urls = [
            f"{self.source.url}/search/index.htm?query=rolex&countryIds=97&sortOrder=PRICE_DESC",  # HK country ID
            f"{self.source.url}/search/index.htm?query=patek+philippe&countryIds=97",
            f"{self.source.url}/search/index.htm?query=audemars+piguet&countryIds=97",
            f"{self.source.url}/search/index.htm?query=omega&countryIds=97",
        ]
        
        for url in urls:
            html = await self.fetch(url)
            if not html:
                continue
            soup = BeautifulSoup(html, "html.parser")
            items = soup.find_all("div", class_="article-item-container")
            
            for item in items[:20]:  # Limit per page
                try:
                    title_el = item.find("a", class_="text-bold")
                    title = title_el.get_text(strip=True) if title_el else ""
                    link = title_el["href"] if title_el else ""
                    if link and not link.startswith("http"):
                        link = f"{self.source.url}{link}"
                    
                    price_el = item.find("span", class_="price")
                    price_text = price_el.get_text(strip=True) if price_el else ""
                    price_usd = self._parse_price(price_text)
                    price_hkd = int(price_usd * USD_TO_HKD) if price_usd else None
                    
                    img_el = item.find("img")
                    photo = img_el.get("data-src") or img_el.get("src", "") if img_el else ""
                    
                    brand = self._extract_brand(title)
                    reference = self._extract_reference(title)
                    
                    watches.append(ScrapedWatch(
                        source=self.source.id,
                        brand=brand,
                        model=title,
                        reference=reference,
                        price_hkd=price_hkd,
                        price_usd=price_usd,
                        condition=None,
                        box_papers=None,
                        location="Hong Kong",
                        seller_type="grey_market_dealer",
                        seller_name=None,
                        seller_verified=False,
                        photos=[photo] if photo else [],
                        listing_url=link,
                        external_id=None,
                        description=title,
                        year=None,
                        material=None,
                        diameter_mm=None,
                        dial_color=None,
                        movement=None,
                        bracelet=None,
                        limited_edition=False,
                        payment_methods=["credit_card", "bank_transfer", "PayPal", "escrow"],
                        district=None,
                        meets_in_person=False,
                        scraped_at=datetime.utcnow().isoformat() + "Z",
                        raw_data={"title": title, "price_text": price_text},
                    ))
                except Exception as e:
                    logger.error(f"[{self.source.id}] Parse error: {e}")
                    continue
        
        logger.info(f"[{self.source.id}] Scraped {len(watches)} watches")
        return watches
    
    def _parse_price(self, text: str) -> Optional[int]:
        import re
        nums = re.findall(r"[\d,]+", text.replace(",", ""))
        if nums:
            try:
                return int(nums[0])
            except ValueError:
                pass
        return None
    
    def _extract_brand(self, title: str) -> str:
        brands = ["Rolex", "Patek Philippe", "Audemars Piguet", "Omega", "Cartier", 
                  "TAG Heuer", "Breitling", "IWC", "Panerai", "Tudor", "Jaeger-LeCoultre",
                  "Vacheron Constantin", "A. Lange & Söhne", "Richard Mille", "Hublot"]
        t = title.lower()
        for b in brands:
            if b.lower() in t:
                return b
        return "Unknown"
    
    def _extract_reference(self, title: str) -> Optional[str]:
        import re
        # Common reference patterns: 126610LN, 5711/1A, 15202ST
        matches = re.findall(r"\b\d{4,6}[A-Z]{0,3}\b|\b\d{4}/\d[A-Z]+\b", title)
        return matches[0] if matches else None


class CarousellScraper(BaseScraper):
    """Scraper for Carousell HK watch listings."""
    
    async def scrape(self) -> List[ScrapedWatch]:
        watches = []
        search_urls = [
            f"{self.source.url}/search/watches/?query=rolex",
            f"{self.source.url}/search/watches/?query=patek",
            f"{self.source.url}/search/watches/?query=omega",
        ]
        
        for url in search_urls:
            html = await self.fetch(url)
            if not html:
                continue
            soup = BeautifulSoup(html, "html.parser")
            # Carousell uses dynamic JS loading; this is a simplified approach
            items = soup.find_all("div", attrs={"data-testid": lambda x: x and "listing-card" in x})
            
            for item in items[:15]:
                try:
                    title_el = item.find("p")
                    title = title_el.get_text(strip=True) if title_el else ""
                    link_el = item.find("a", href=True)
                    link = f"{self.source.url}{link_el['href']}" if link_el else ""
                    
                    price_el = item.find("span", string=lambda x: x and "$" in x)
                    price_text = price_el.get_text(strip=True) if price_el else ""
                    price_hkd = self._parse_hkd(price_text)
                    
                    img_el = item.find("img")
                    photo = img_el.get("src", "") if img_el else ""
                    
                    brand = self._extract_brand(title)
                    reference = self._extract_reference(title)
                    
                    watches.append(ScrapedWatch(
                        source=self.source.id,
                        brand=brand,
                        model=title,
                        reference=reference,
                        price_hkd=price_hkd,
                        price_usd=int(price_hkd / USD_TO_HKD) if price_hkd else None,
                        condition=None,
                        box_papers=None,
                        location="Hong Kong",
                        seller_type="private",
                        seller_name=None,
                        seller_verified=False,
                        photos=[photo] if photo else [],
                        listing_url=link,
                        external_id=None,
                        description=title,
                        year=None,
                        material=None,
                        diameter_mm=None,
                        dial_color=None,
                        movement=None,
                        bracelet=None,
                        limited_edition=False,
                        payment_methods=["cash", "FPS", "PayMe", "bank_transfer"],
                        district=None,
                        meets_in_person=True,
                        scraped_at=datetime.utcnow().isoformat() + "Z",
                        raw_data={"title": title, "price_text": price_text},
                    ))
                except Exception as e:
                    logger.error(f"[{self.source.id}] Parse error: {e}")
                    continue
        
        logger.info(f"[{self.source.id}] Scraped {len(watches)} watches")
        return watches
    
    def _parse_hkd(self, text: str) -> Optional[int]:
        import re
        nums = re.findall(r"[\d,]+", text.replace(",", ""))
        if nums:
            try:
                return int(nums[0])
            except ValueError:
                pass
        return None
    
    def _extract_brand(self, title: str) -> str:
        brands = ["Rolex", "Patek", "Audemars Piguet", "Omega", "Cartier", 
                  "TAG Heuer", "Breitling", "IWC", "Panerai", "Tudor"]
        t = title.lower()
        for b in brands:
            if b.lower() in t:
                return b
        return "Unknown"
    
    def _extract_reference(self, title: str) -> Optional[str]:
        import re
        matches = re.findall(r"\b\d{4,6}[A-Z]{0,3}\b|\b\d{4}/\d[A-Z]+\b", title)
        return matches[0] if matches else None


class GenericHtmlScraper(BaseScraper):
    """Generic scraper for dealer websites with common patterns."""
    
    async def scrape(self) -> List[ScrapedWatch]:
        watches = []
        html = await self.fetch(self.source.url)
        if not html:
            return watches
        
        soup = BeautifulSoup(html, "html.parser")
        
        # Try common product listing selectors
        selectors = [
            ".product-item", ".watch-item", ".listing-item",
            "[data-product]", ".product-card", ".watch-card",
        ]
        
        items = []
        for sel in selectors:
            items = soup.find_all("div", class_=lambda x: x and sel.replace(".", "") in x)
            if items:
                break
        
        for item in items[:20]:
            try:
                title_el = item.find(["h2", "h3", "h4", "a", "p"], class_=lambda x: x and "title" in str(x).lower())
                title = title_el.get_text(strip=True) if title_el else ""
                
                link_el = item.find("a", href=True)
                link = link_el["href"] if link_el else self.source.url
                if link and not link.startswith("http"):
                    link = f"{self.source.url}{link}"
                
                price_el = item.find(string=lambda x: x and any(c in x for c in ["$", "HKD", "USD", "€", "£"]))
                price_text = price_el.get_text(strip=True) if hasattr(price_el, "get_text") else str(price_el or "")
                price_hkd = self._parse_price(price_text)
                
                img_el = item.find("img")
                photo = img_el.get("src", "") if img_el else ""
                
                brand = self._extract_brand(title)
                reference = self._extract_reference(title)
                
                watches.append(ScrapedWatch(
                    source=self.source.id,
                    brand=brand,
                    model=title,
                    reference=reference,
                    price_hkd=price_hkd,
                    price_usd=int(price_hkd / USD_TO_HKD) if price_hkd else None,
                    condition=None,
                    box_papers=None,
                    location="Hong Kong",
                    seller_type="dealer",
                    seller_name=self.source.name,
                    seller_verified=self.source.verified if hasattr(self.source, "verified") else False,
                    photos=[photo] if photo else [],
                    listing_url=link,
                    external_id=None,
                    description=title,
                    year=None,
                    material=None,
                    diameter_mm=None,
                    dial_color=None,
                    movement=None,
                    bracelet=None,
                    limited_edition=False,
                    payment_methods=self.source.payment_methods or [],
                    district=self.source.district,
                    meets_in_person=True,
                    scraped_at=datetime.utcnow().isoformat() + "Z",
                    raw_data={"title": title, "price_text": price_text},
                ))
            except Exception as e:
                logger.error(f"[{self.source.id}] Parse error: {e}")
                continue
        
        logger.info(f"[{self.source.id}] Scraped {len(watches)} watches")
        return watches
    
    def _parse_price(self, text: str) -> Optional[int]:
        import re
        nums = re.findall(r"[\d,]+", text.replace(",", ""))
        if nums:
            try:
                return int(nums[0])
            except ValueError:
                pass
        return None
    
    def _extract_brand(self, title: str) -> str:
        brands = ["Rolex", "Patek Philippe", "Audemars Piguet", "Omega", "Cartier", 
                  "TAG Heuer", "Breitling", "IWC", "Panerai", "Tudor"]
        t = title.lower()
        for b in brands:
            if b.lower() in t:
                return b
        return "Unknown"
    
    def _extract_reference(self, title: str) -> Optional[str]:
        import re
        matches = re.findall(r"\b\d{4,6}[A-Z]{0,3}\b|\b\d{4}/\d[A-Z]+\b", title)
        return matches[0] if matches else None


class CrawlerOrchestrator:
    """Orchestrates all crawler agents."""
    
    def __init__(self):
        self.sources = get_active_sources()
        self.results: List[ScrapedWatch] = []
    
    def get_scraper(self, source: WatchSource) -> BaseScraper:
        if "chrono24" in source.id:
            return Chrono24Scraper(source)
        elif source.id == "carousell_hk":
            return CarousellScraper(source)
        else:
            return GenericHtmlScraper(source)
    
    async def run_all(self, source_ids: Optional[List[str]] = None) -> List[ScrapedWatch]:
        target_sources = {k: v for k, v in self.sources.items() if not source_ids or k in source_ids}
        
        tasks = []
        for src_id, source in target_sources.items():
            scraper = self.get_scraper(source)
            tasks.append(self._scrape_with_cleanup(scraper))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        all_watches = []
        for r in results:
            if isinstance(r, list):
                all_watches.extend(r)
            elif isinstance(r, Exception):
                logger.error(f"Scraper failed: {r}")
        
        self.results = all_watches
        logger.info(f"Total watches scraped across all sources: {len(all_watches)}")
        return all_watches
    
    async def _scrape_with_cleanup(self, scraper: BaseScraper) -> List[ScrapedWatch]:
        try:
            watches = await scraper.scrape()
            await scraper.close()
            return watches
        except Exception as e:
            await scraper.close()
            raise e


if __name__ == "__main__":
    async def demo():
        orch = CrawlerOrchestrator()
        watches = await orch.run_all(source_ids=["chrono24", "carousell_hk"])
        print(f"Scraped {len(watches)} watches")
        for w in watches[:3]:
            print(json.dumps(asdict(w), indent=2, default=str))
    
    asyncio.run(demo())
