"""
Script to process the sample trademark document and generate assessment report.
"""

import os
import sys
from dotenv import load_dotenv
from risk_assessor import RiskAssessor
from report_generator import ReportGenerator
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()


def main():
    """Process the sample trademark document."""
    
    # Sample document path
    sample_doc = "TEAR, POUR, LIVE MORE _FULL.pdf"
    
    if not os.path.exists(sample_doc):
        logger.error(f"Sample document not found: {sample_doc}")
        sys.exit(1)
    
    # Check API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.error("OPENAI_API_KEY not found. Please set it in .env file.")
        sys.exit(1)
    
    try:
        logger.info("=" * 80)
        logger.info("TRADEMARK RISK ASSESSMENT - SAMPLE DOCUMENT")
        logger.info("=" * 80)
        
        # Initialize components
        logger.info("Initializing risk assessment system...")
        assessor = RiskAssessor(api_key=api_key)
        report_generator = ReportGenerator()
        
        # Assess document
        logger.info(f"Processing document: {sample_doc}")
        assessment = assessor.assess_document(sample_doc)
        
        # Generate reports in all formats
        logger.info("Generating reports...")
        
        # Text report
        text_output = "risk_assessment_report.txt"
        report_generator.save_report(assessment, text_output, format="text")
        logger.info(f"✓ Text report saved: {text_output}")
        
        # Markdown report
        md_output = "risk_assessment_report.md"
        report_generator.save_report(assessment, md_output, format="markdown")
        logger.info(f"✓ Markdown report saved: {md_output}")
        
        # JSON report
        json_output = "risk_assessment_report.json"
        report_generator.save_report(assessment, json_output, format="json")
        logger.info(f"✓ JSON report saved: {json_output}")
        
        # Print summary
        logger.info("")
        logger.info("=" * 80)
        logger.info("ASSESSMENT SUMMARY")
        logger.info("=" * 80)
        
        doc_info = assessment.get("document_info", {})
        logger.info(f"Mark: {doc_info.get('mark', 'Not specified')}")
        logger.info(f"Goods/Services: {doc_info.get('goods_services', 'Not specified')[:100]}...")
        
        summary = assessment.get("summary", {})
        logger.info("")
        logger.info(f"Total Issues Identified: {summary.get('total_issues', 0)}")
        logger.info(f"  - HIGH Risk: {summary.get('high_risk', 0)}")
        logger.info(f"  - MEDIUM-HIGH Risk: {summary.get('medium_high_risk', 0)}")
        logger.info(f"  - MEDIUM Risk: {summary.get('medium_risk', 0)}")
        logger.info(f"  - MEDIUM-LOW Risk: {summary.get('medium_low_risk', 0)}")
        logger.info(f"  - LOW Risk: {summary.get('low_risk', 0)}")
        
        logger.info("")
        logger.info("=" * 80)
        logger.info("Assessment complete! Check the report files for details.")
        logger.info("=" * 80)
        
    except Exception as e:
        logger.error(f"Error during assessment: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
