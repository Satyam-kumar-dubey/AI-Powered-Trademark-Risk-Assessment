"""
Report Generation Module
Generates structured risk assessment reports in multiple formats.
"""

from typing import Dict, List
from datetime import datetime
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates structured risk assessment reports."""
    
    def __init__(self):
        pass
    
    def generate_text_report(self, assessment: Dict) -> str:
        """Generate a human-readable text report."""
        report = []
        report.append("=" * 80)
        report.append("TRADEMARK RISK ASSESSMENT REPORT")
        report.append("=" * 80)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Document Information
        doc_info = assessment.get("document_info", {})
        report.append("DOCUMENT INFORMATION")
        report.append("-" * 80)
        report.append(f"Mark: {doc_info.get('mark', 'Not specified')}")
        report.append(f"Goods/Services: {doc_info.get('goods_services', 'Not specified')}")
        report.append(f"Class: {doc_info.get('class', 'Not specified')}")
        report.append(f"Applicant: {doc_info.get('applicant', 'Not specified')}")
        report.append(f"Serial Number: {doc_info.get('serial_number', 'Not specified')}")
        report.append(f"Filing Date: {doc_info.get('filing_date', 'Not specified')}")
        report.append("")
        
        # Summary
        summary = assessment.get("summary", {})
        report.append("RISK SUMMARY")
        report.append("-" * 80)
        report.append(f"Total Issues Identified: {summary.get('total_issues', 0)}")
        report.append(f"  - HIGH Risk: {summary.get('high_risk', 0)}")
        report.append(f"  - MEDIUM-HIGH Risk: {summary.get('medium_high_risk', 0)}")
        report.append(f"  - MEDIUM Risk: {summary.get('medium_risk', 0)}")
        report.append(f"  - MEDIUM-LOW Risk: {summary.get('medium_low_risk', 0)}")
        report.append(f"  - LOW Risk: {summary.get('low_risk', 0)}")
        report.append("")
        
        # Issues by Risk Level
        issues = assessment.get("issues", [])
        if issues:
            report.append("DETAILED RISK ASSESSMENT")
            report.append("=" * 80)
            
            # Group by risk level
            risk_groups = {}
            for issue in issues:
                risk_level = issue.get("risk_level", "UNKNOWN")
                if risk_level not in risk_groups:
                    risk_groups[risk_level] = []
                risk_groups[risk_level].append(issue)
            
            # Print in order: HIGH, MEDIUM-HIGH, MEDIUM, MEDIUM-LOW, LOW
            risk_order = ["HIGH", "MEDIUM-HIGH", "MEDIUM", "MEDIUM-LOW", "LOW"]
            for risk_level in risk_order:
                if risk_level in risk_groups:
                    report.append("")
                    report.append(f"RISK CATEGORY: {risk_level}")
                    report.append("-" * 80)
                    
                    for i, issue in enumerate(risk_groups[risk_level], 1):
                        report.append("")
                        report.append(f"Issue #{i}: {issue.get('issue', 'Unknown issue')}")
                        
                        # Citations
                        citations = issue.get("tmep_citations", [])
                        if citations:
                            citations_str = ", ".join([f"§{c}" for c in citations])
                            report.append(f"TMEP Citation(s): {citations_str}")
                        
                        # Validation status
                        validation_status = issue.get("citation_validation_status", "unknown")
                        if validation_status == "unverified":
                            report.append(f"Citation Validation: ⚠️  UNVERIFIED")
                        
                        # Confidence
                        confidence = issue.get("confidence", 0.0)
                        confidence_pct = int(confidence * 100)
                        report.append(f"Confidence: {confidence_pct}%")
                        
                        # Reasoning
                        reasoning = issue.get("reasoning", "")
                        if reasoning:
                            report.append(f"Reasoning: {reasoning}")
                        
                        # Risk description
                        risk_desc = issue.get("risk_description", "")
                        if risk_desc:
                            report.append(f"Risk Description: {risk_desc}")
                        
                        # Assessment factors
                        report.append("Assessment Factors:")
                        report.append(f"  - Likelihood of Rejection: {issue.get('likelihood_of_rejection', 0.0):.1%}")
                        report.append(f"  - Ease of Overcoming: {issue.get('ease_of_overcoming', 0.0):.1%}")
                        report.append(f"  - Legal Precedent Strength: {issue.get('legal_precedent_strength', 0.0):.1%}")
                        report.append(f"  - Time/Cost Impact: {issue.get('time_cost_impact', 0.0):.1%}")
        else:
            report.append("")
            report.append("No issues identified in this assessment.")
        
        report.append("")
        report.append("=" * 80)
        report.append("END OF REPORT")
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def generate_json_report(self, assessment: Dict) -> str:
        """Generate a JSON report for programmatic access."""
        return json.dumps(assessment, indent=2, default=str)
    
    def generate_markdown_report(self, assessment: Dict) -> str:
        """Generate a Markdown-formatted report."""
        report = []
        report.append("# Trademark Risk Assessment Report")
        report.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Document Information
        doc_info = assessment.get("document_info", {})
        report.append("## Document Information")
        report.append("")
        report.append(f"- **Mark:** {doc_info.get('mark', 'Not specified')}")
        report.append(f"- **Goods/Services:** {doc_info.get('goods_services', 'Not specified')}")
        report.append(f"- **Class:** {doc_info.get('class', 'Not specified')}")
        report.append(f"- **Applicant:** {doc_info.get('applicant', 'Not specified')}")
        report.append("")
        
        # Summary
        summary = assessment.get("summary", {})
        report.append("## Risk Summary")
        report.append("")
        report.append(f"**Total Issues:** {summary.get('total_issues', 0)}")
        report.append("")
        report.append("| Risk Level | Count |")
        report.append("|------------|-------|")
        report.append(f"| HIGH | {summary.get('high_risk', 0)} |")
        report.append(f"| MEDIUM-HIGH | {summary.get('medium_high_risk', 0)} |")
        report.append(f"| MEDIUM | {summary.get('medium_risk', 0)} |")
        report.append(f"| MEDIUM-LOW | {summary.get('medium_low_risk', 0)} |")
        report.append(f"| LOW | {summary.get('low_risk', 0)} |")
        report.append("")
        
        # Issues
        issues = assessment.get("issues", [])
        if issues:
            report.append("## Detailed Risk Assessment")
            report.append("")
            
            risk_groups = {}
            for issue in issues:
                risk_level = issue.get("risk_level", "UNKNOWN")
                if risk_level not in risk_groups:
                    risk_groups[risk_level] = []
                risk_groups[risk_level].append(issue)
            
            risk_order = ["HIGH", "MEDIUM-HIGH", "MEDIUM", "MEDIUM-LOW", "LOW"]
            for risk_level in risk_order:
                if risk_level in risk_groups:
                    report.append(f"### {risk_level} Risk Issues")
                    report.append("")
                    
                    for i, issue in enumerate(risk_groups[risk_level], 1):
                        report.append(f"#### Issue {i}: {issue.get('issue', 'Unknown')}")
                        report.append("")
                        
                        citations = issue.get("tmep_citations", [])
                        if citations:
                            citations_str = ", ".join([f"§{c}" for c in citations])
                            report.append(f"**TMEP Citations:** {citations_str}")
                            report.append("")
                        
                        confidence = issue.get("confidence", 0.0)
                        confidence_pct = int(confidence * 100)
                        report.append(f"**Confidence:** {confidence_pct}%")
                        report.append("")
                        
                        reasoning = issue.get("reasoning", "")
                        if reasoning:
                            report.append(f"**Reasoning:** {reasoning}")
                            report.append("")
                        
                        report.append("**Assessment Factors:**")
                        report.append(f"- Likelihood of Rejection: {issue.get('likelihood_of_rejection', 0.0):.1%}")
                        report.append(f"- Ease of Overcoming: {issue.get('ease_of_overcoming', 0.0):.1%}")
                        report.append(f"- Legal Precedent Strength: {issue.get('legal_precedent_strength', 0.0):.1%}")
                        report.append(f"- Time/Cost Impact: {issue.get('time_cost_impact', 0.0):.1%}")
                        report.append("")
        
        return "\n".join(report)
    
    def save_report(self, assessment: Dict, output_path: str, format: str = "text"):
        """Save report to file."""
        if format == "json":
            content = self.generate_json_report(assessment)
        elif format == "markdown":
            content = self.generate_markdown_report(assessment)
        else:
            content = self.generate_text_report(assessment)
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        logger.info(f"Report saved to {output_path}")
