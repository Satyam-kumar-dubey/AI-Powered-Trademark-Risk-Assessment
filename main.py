"""
Main Application Entry Point
Trademark Risk Assessment System
"""

import os
import sys
import argparse
from dotenv import load_dotenv
import logging

from risk_assessor import RiskAssessor
from report_generator import ReportGenerator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()


def main():
    parser = argparse.ArgumentParser(
        description="AI-Powered Trademark Risk Assessment System"
    )
    parser.add_argument(
        "document",
        type=str,
        help="Path to trademark document (PDF)"
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default="risk_assessment_report.txt",
        help="Output file path for the report"
    )
    parser.add_argument(
        "--format",
        "-f",
        type=str,
        choices=["text", "markdown", "json"],
        default="text",
        help="Output format (text, markdown, json)"
    )
    parser.add_argument(
        "--model",
        "-m",
        type=str,
        default="gpt-4-turbo-preview",
        help="OpenAI model to use"
    )
    
    args = parser.parse_args()
    
    # Check if API key is set
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.error("OPENAI_API_KEY not found in environment variables.")
        logger.error("Please set it in .env file or export it.")
        sys.exit(1)
    
    # Check if document exists
    if not os.path.exists(args.document):
        logger.error(f"Document not found: {args.document}")
        sys.exit(1)
    
    try:
        # Initialize components
        logger.info("Initializing risk assessment system...")
        assessor = RiskAssessor(api_key=api_key, model_name=args.model)
        report_generator = ReportGenerator()
        
        # Assess document
        logger.info(f"Assessing document: {args.document}")
        assessment = assessor.assess_document(args.document)
        
        # Generate report
        logger.info(f"Generating {args.format} report...")
        report_generator.save_report(assessment, args.output, format=args.format)
        
        # Print summary to console
        summary = assessment.get("summary", {})
        logger.info("=" * 60)
        logger.info("ASSESSMENT COMPLETE")
        logger.info("=" * 60)
        logger.info(f"Total Issues: {summary.get('total_issues', 0)}")
        logger.info(f"  HIGH Risk: {summary.get('high_risk', 0)}")
        logger.info(f"  MEDIUM-HIGH Risk: {summary.get('medium_high_risk', 0)}")
        logger.info(f"  MEDIUM Risk: {summary.get('medium_risk', 0)}")
        logger.info(f"  MEDIUM-LOW Risk: {summary.get('medium_low_risk', 0)}")
        logger.info(f"  LOW Risk: {summary.get('low_risk', 0)}")
        logger.info(f"\nReport saved to: {args.output}")
        
    except Exception as e:
        logger.error(f"Error during assessment: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
