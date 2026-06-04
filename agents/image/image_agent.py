"""
HK Watch Hunter - Image Analysis / Verification Agent
Photo verification, quality scoring, fake detection, reverse image search.
"""

import logging
import os
import tempfile
import hashlib
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path

import httpx
import numpy as np

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

from backend.config.settings import settings

logger = logging.getLogger("image_agent")

@dataclass
class ImageAnalysisResult:
    photo_url: str
    local_path: Optional[str]
    download_success: bool
    resolution: Tuple[int, int]
    quality_score: float  # 0-100
    is_stock_photo: bool
    stock_photo_confidence: float
    fake_risk_score: float  # 0-100
    serial_visible: bool
    serial_text: Optional[str]
    photo_hash: str
    error: Optional[str]


class ImageVerificationAgent:
    """
    Image Analysis / Verification Agent
    - Downloads and analyzes listing photos
    - Detects stock photos vs actual photos
    - Quality scoring (lighting, angles, detail)
    - Basic fake risk indicators
    - Serial number extraction (OCR placeholder)
    """
    
    # Quality scoring weights
    MIN_RESOLUTION = 800
    IDEAL_RESOLUTION = 2000
    
    def __init__(self, temp_dir: str = None):
        self.temp_dir = temp_dir or settings.IMAGE_TEMP_DIR
        os.makedirs(self.temp_dir, exist_ok=True)
        self.client = httpx.AsyncClient(timeout=30.0)
        self.stock_photo_hashes: set = set()  # Known stock photo hashes
    
    async def close(self):
        await self.client.aclose()
    
    async def download_image(self, url: str) -> Optional[str]:
        """Download image to temp directory. Returns local path."""
        try:
            ext = ".jpg"
            if ".png" in url.lower():
                ext = ".png"
            elif ".webp" in url.lower():
                ext = ".webp"
            
            filename = hashlib.sha256(url.encode()).hexdigest()[:16] + ext
            local_path = os.path.join(self.temp_dir, filename)
            
            if os.path.exists(local_path):
                return local_path
            
            resp = await self.client.get(url, headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                "Referer": "https://www.google.com/",
            })
            
            if resp.status_code == 200:
                with open(local_path, "wb") as f:
                    f.write(resp.content)
                return local_path
            else:
                logger.warning(f"Failed to download {url}: HTTP {resp.status_code}")
                return None
        except Exception as e:
            logger.error(f"Error downloading {url}: {e}")
            return None
    
    def _get_resolution(self, local_path: str) -> Tuple[int, int]:
        """Get image resolution."""
        try:
            if PIL_AVAILABLE:
                with Image.open(local_path) as img:
                    return img.size
            elif CV2_AVAILABLE:
                img = cv2.imread(local_path)
                if img is not None:
                    h, w = img.shape[:2]
                    return (w, h)
            return (0, 0)
        except Exception as e:
            logger.error(f"Error reading resolution: {e}")
            return (0, 0)
    
    def _calculate_quality_score(self, local_path: str, width: int, height: int) -> float:
        """
        Calculate photo quality score (0-100).
        Factors: resolution, sharpness, brightness variance, color depth.
        """
        score = 0.0
        
        # Resolution score (0-40)
        min_dim = min(width, height)
        if min_dim >= self.IDEAL_RESOLUTION:
            score += 40
        elif min_dim >= self.MIN_RESOLUTION:
            score += 30 * (min_dim / self.IDEAL_RESOLUTION)
        else:
            score += 10 * (min_dim / self.MIN_RESOLUTION)
        
        if not CV2_AVAILABLE:
            return min(score, 100)
        
        try:
            img = cv2.imread(local_path)
            if img is None:
                return min(score, 100)
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Sharpness score (0-30) using Laplacian variance
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            sharpness_score = min(30, laplacian_var / 100)
            score += sharpness_score
            
            # Brightness variance (0-20) - good photos have contrast
            brightness_std = np.std(gray)
            contrast_score = min(20, brightness_std / 10)
            score += contrast_score
            
            # Color richness (0-10)
            if len(img.shape) == 3:
                hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
                saturation_mean = np.mean(hsv[:, :, 1])
                color_score = min(10, saturation_mean / 25)
                score += color_score
            
        except Exception as e:
            logger.error(f"Error calculating quality: {e}")
        
        return min(score, 100)
    
    def _detect_stock_photo(self, local_path: str, width: int, height: int) -> Tuple[bool, float]:
        """
        Detect if image is a stock photo.
        Heuristics: perfect white background, no shadows, studio lighting,
        common aspect ratios, known stock watermarks.
        """
        if not CV2_AVAILABLE:
            return (False, 0.0)
        
        try:
            img = cv2.imread(local_path)
            if img is None:
                return (False, 0.0)
            
            confidence = 0.0
            
            # Check for white background (common in stock photos)
            h, w = img.shape[:2]
            border = img[:h//10, :, :]  # Top 10%
            white_pixels = np.sum(np.all(border > 240, axis=2))
            white_ratio = white_pixels / (border.shape[0] * border.shape[1])
            if white_ratio > 0.8:
                confidence += 0.3
            
            # Check for uniform lighting (low variance in background)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            bg_mask = gray > 200
            if np.sum(bg_mask) > 0:
                bg_variance = np.var(gray[bg_mask])
                if bg_variance < 100:
                    confidence += 0.25
            
            # Check aspect ratio (stock photos often 1:1 or 4:3)
            aspect = width / height
            if abs(aspect - 1.0) < 0.05 or abs(aspect - 1.33) < 0.05:
                confidence += 0.15
            
            # File hash check against known stock photos
            with open(local_path, "rb") as f:
                file_hash = hashlib.sha256(f.read()).hexdigest()
            if file_hash in self.stock_photo_hashes:
                confidence += 0.5
            
            is_stock = confidence > 0.5
            return (is_stock, min(confidence, 1.0))
            
        except Exception as e:
            logger.error(f"Error detecting stock photo: {e}")
            return (False, 0.0)
    
    def _calculate_fake_risk(self, local_path: str, width: int, height: int) -> float:
        """
        Calculate fake watch risk score (0-100).
        This is a heuristic-based preliminary score.
        A production system would use a trained CNN model.
        """
        risk = 0.0
        
        if not CV2_AVAILABLE:
            return risk
        
        try:
            img = cv2.imread(local_path)
            if img is None:
                return risk
            
            # Low resolution = higher fake risk (sellers hide details)
            min_dim = min(width, height)
            if min_dim < 600:
                risk += 20
            elif min_dim < 1000:
                risk += 10
            
            # Stock photo = moderate risk (might not match actual item)
            is_stock, stock_conf = self._detect_stock_photo(local_path, width, height)
            if is_stock:
                risk += 15 * stock_conf
            
            # Blurry photos = higher risk (hiding details)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            if laplacian_var < 50:
                risk += 15
            
            # Too few angles (single photo) = higher risk
            # This would be checked at the listing level, not single photo
            
        except Exception as e:
            logger.error(f"Error calculating fake risk: {e}")
        
        return min(risk, 100)
    
    def _extract_serial(self, local_path: str) -> Tuple[bool, Optional[str]]:
        """
        Extract serial number from photo using OCR.
        Placeholder - would use pytesseract or similar in production.
        """
        # In production: use pytesseract.image_to_string() on zoomed rehaut region
        # For now, return placeholder
        return (False, None)
    
    def _compute_hash(self, local_path: str) -> str:
        """Compute perceptual hash for deduplication."""
        try:
            with open(local_path, "rb") as f:
                return hashlib.sha256(f.read()).hexdigest()[:16]
        except:
            return ""
    
    async def analyze_photo(self, photo_url: str) -> ImageAnalysisResult:
        """Full analysis of a single photo."""
        local_path = await self.download_image(photo_url)
        
        if not local_path:
            return ImageAnalysisResult(
                photo_url=photo_url,
                local_path=None,
                download_success=False,
                resolution=(0, 0),
                quality_score=0.0,
                is_stock_photo=False,
                stock_photo_confidence=0.0,
                fake_risk_score=0.0,
                serial_visible=False,
                serial_text=None,
                photo_hash="",
                error="Download failed",
            )
        
        width, height = self._get_resolution(local_path)
        quality = self._calculate_quality_score(local_path, width, height)
        is_stock, stock_conf = self._detect_stock_photo(local_path, width, height)
        fake_risk = self._calculate_fake_risk(local_path, width, height)
        serial_visible, serial_text = self._extract_serial(local_path)
        photo_hash = self._compute_hash(local_path)
        
        return ImageAnalysisResult(
            photo_url=photo_url,
            local_path=local_path,
            download_success=True,
            resolution=(width, height),
            quality_score=round(quality, 1),
            is_stock_photo=is_stock,
            stock_photo_confidence=round(stock_conf, 2),
            fake_risk_score=round(fake_risk, 1),
            serial_visible=serial_visible,
            serial_text=serial_text,
            photo_hash=photo_hash,
            error=None,
        )
    
    async def analyze_listing_photos(self, photo_urls: List[str]) -> Dict:
        """Analyze all photos for a listing and return aggregate scores."""
        if not photo_urls:
            return {
                "photo_count": 0,
                "avg_quality_score": 0.0,
                "has_stock_photos": False,
                "stock_photo_count": 0,
                "avg_fake_risk": 0.0,
                "max_fake_risk": 0.0,
                "all_serials": [],
                "photo_hashes": [],
                "results": [],
            }
        
        results = []
        for url in photo_urls:
            result = await self.analyze_photo(url)
            results.append(result)
        
        successful = [r for r in results if r.download_success]
        
        if not successful:
            return {
                "photo_count": len(photo_urls),
                "avg_quality_score": 0.0,
                "has_stock_photos": False,
                "stock_photo_count": 0,
                "avg_fake_risk": 0.0,
                "max_fake_risk": 0.0,
                "all_serials": [],
                "photo_hashes": [],
                "results": [r.__dict__ for r in results],
            }
        
        avg_quality = np.mean([r.quality_score for r in successful])
        stock_count = sum(1 for r in successful if r.is_stock_photo)
        fake_scores = [r.fake_risk_score for r in successful]
        avg_fake = np.mean(fake_scores)
        max_fake = max(fake_scores)
        serials = [r.serial_text for r in successful if r.serial_visible and r.serial_text]
        hashes = [r.photo_hash for r in successful]
        
        return {
            "photo_count": len(photo_urls),
            "successful_downloads": len(successful),
            "avg_quality_score": round(avg_quality, 1),
            "has_stock_photos": stock_count > 0,
            "stock_photo_count": stock_count,
            "avg_fake_risk": round(avg_fake, 1),
            "max_fake_risk": round(max_fake, 1),
            "all_serials": serials,
            "photo_hashes": hashes,
            "results": [r.__dict__ for r in results],
        }
    
    async def reverse_image_search(self, photo_url: str) -> List[Dict]:
        """
        Reverse image search to find where else a photo appears.
        Placeholder - would integrate with Google Images API or TinEye.
        """
        # Production: Use Google Custom Search API or TinEye API
        return []


if __name__ == "__main__":
    import asyncio
    
    async def demo():
        agent = ImageVerificationAgent()
        
        # Test with a sample image URL
        result = await agent.analyze_photo(
            "https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=800"
        )
        import json
        print(json.dumps(result.__dict__, indent=2, default=str))
        
        await agent.close()
    
    asyncio.run(demo())
