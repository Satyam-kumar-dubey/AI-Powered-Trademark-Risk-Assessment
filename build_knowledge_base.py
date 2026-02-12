"""
Script to build TMEP knowledge base from text sources.
Run this before using the risk assessment system.
"""

from tmep_knowledge_base import TMEPKnowledgeBase
from tmep_scraper import TMEPScraper
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Build TMEP knowledge base."""
    logger.info("Building TMEP knowledge base...")
    
    # Initialize components
    scraper = TMEPScraper()
    kb = TMEPKnowledgeBase()
    
    # Get TMEP text (in production, this would be full TMEP content)
    logger.info("Fetching TMEP content...")
    tmep_text = scraper.get_tmep_text_sample()
    
    # For a full implementation, you would:
    # 1. Scrape all TMEP sections
    # 2. Or download official TMEP text/PDF from USPTO
    # 3. Process and chunk the content
    
    logger.info("Creating vector database...")
    kb.build_knowledge_base(tmep_text)
    
    logger.info("Knowledge base built successfully!")
    logger.info(f"Database saved to: {kb.persist_directory}")


if __name__ == "__main__":
    main()
