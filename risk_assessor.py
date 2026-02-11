"""
AI-Powered Risk Assessment Engine
Analyzes trademark documents and identifies legal risks with TMEP citations.
"""

import os
from typing import List, Dict, Optional
import json
import re
import logging

from langchain_community.chat_models import ChatOllama
from langchain.prompts import ChatPromptTemplate

from document_processor import DocumentProcessor
from tmep_knowledge_base import TMEPKnowledgeBase
from risk_categorization import RiskCategorizer, RiskLevel, RiskCriteria

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RiskAssessor:
    """Main risk assessment engine."""

    def __init__(self, model_name: str = "llama3.1"):
        """Initialize local LLM + local knowledge base (no OpenAI needed)."""

        # Local LLM via Ollama (free, runs on your machine)
        self.llm = ChatOllama(
            model=model_name,
            temperature=0.1  # Low temperature for more consistent, factual output
        )

        self.document_processor = DocumentProcessor()

        # Local TMEP KB (you already switched this to HuggingFace embeddings)
        self.tmep_kb = TMEPKnowledgeBase()

        self.risk_categorizer = RiskCategorizer()

        # Try to load existing knowledge base
        try:
            self.tmep_kb.load_knowledge_base()
        except Exception:
            logger.warning("TMEP knowledge base not found. Will need to build it.")

    def identify_issues(self, document_info: Dict, tmep_context: List[Dict]) -> List[Dict]:
        """Use LLM to identify potential legal issues."""

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert trademark attorney analyzing a trademark application 
against USPTO TMEP guidelines. Your task is to identify potential legal issues that 
could lead to rejection or office actions.

For each issue you identify, provide:
1. A clear description of the issue
2. The specific TMEP section(s) that apply (format: §X.XX or §X.XX(a))
3. Reasoning for why this is an issue
4. Assessment factors:
   - Likelihood of rejection (0.0 to 1.0)
   - Ease of overcoming (0.0 = hard, 1.0 = easy)
   - Legal precedent strength (0.0 = weak, 1.0 = strong)
   - Time/cost impact (0.0 = low, 1.0 = high)

Be specific and cite exact TMEP sections. Only identify real, substantive issues.
Return ONLY a valid JSON array. Do not include any extra text before or after the JSON.
"""),
            ("human", """Analyze this trademark application:

Mark: {mark}
Goods/Services: {goods_services}
Class: {class_num}
Applicant: {applicant}
Basis: {basis}

Relevant TMEP Context:
{tmep_context}

Full Document Text (excerpt):
{document_text}

Identify all potential legal issues and return as JSON array with this structure:
[
  {{
    "issue": "Description of the issue",
    "tmep_citations": ["§1207.01", "§1207.02"],
    "reasoning": "Why this is an issue",
    "likelihood_of_rejection": 0.85,
    "ease_of_overcoming": 0.25,
    "legal_precedent_strength": 0.80,
    "time_cost_impact": 0.70
  }}
]""")
        ])

        # Prepare context
        mark = document_info.get("mark", "Not specified")
        goods_services = document_info.get("goods_services", "Not specified")
        class_num = document_info.get("class", "Not specified")
        applicant = document_info.get("applicant", "Not specified")
        basis = document_info.get("basis", "Not specified")
        document_text = (document_info.get("full_text", "") or "")[:5000]  # Limit text length

        # Format TMEP context
        tmep_context_str = "\n\n".join([
            f"Section: {', '.join(r.get('citations', []))}\nContent: {r.get('content', '')[:500]}"
            for r in (tmep_context or [])[:5]
        ])

        messages = prompt.format_messages(
            mark=mark,
            goods_services=goods_services,
            class_num=class_num,
            applicant=applicant,
            basis=basis,
            tmep_context=tmep_context_str,
            document_text=document_text
        )

        try:
            response = self.llm.invoke(messages)
            content = getattr(response, "content", "") or ""

            # Safer extraction: take first JSON array from response
            start = content.find("[")
            end = content.rfind("]")

            if start != -1 and end != -1 and end > start:
                issues_text = content[start:end + 1]
                issues = json.loads(issues_text)
            else:
                issues = json.loads(content)

            return issues if isinstance(issues, list) else []

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.error(f"Response content (first 800 chars): {content[:800]}")
            return []
        except Exception as e:
            logger.error(f"Error identifying issues: {e}")
            return []

    def validate_citations(self, issues: List[Dict]) -> List[Dict]:
        """Validate TMEP citations against knowledge base."""
        validated_issues: List[Dict] = []

        for issue in issues:
            citations = issue.get("tmep_citations", [])
            validated_citations = []

            for citation in citations:
                # Clean citation format
                citation_clean = str(citation).replace("§", "").strip()

                # Validate against knowledge base
                if self.tmep_kb.validate_citation(citation_clean):
                    validated_citations.append(citation_clean)
                else:
                    logger.warning(f"Citation {citation_clean} not validated. Keeping but flagging.")
                    validated_citations.append(f"{citation_clean} (unverified)")

            issue["tmep_citations"] = validated_citations
            issue["citation_validation_status"] = "validated" if validated_citations else "unverified"
            validated_issues.append(issue)

        return validated_issues

    def categorize_risks(self, issues: List[Dict]) -> List[Dict]:
        """Categorize each issue by risk level."""
        categorized_issues: List[Dict] = []

        for issue in issues:
            criteria = RiskCriteria(
                likelihood_of_rejection=float(issue.get("likelihood_of_rejection", 0.5)),
                ease_of_overcoming=float(issue.get("ease_of_overcoming", 0.5)),
                legal_precedent_strength=float(issue.get("legal_precedent_strength", 0.5)),
                time_cost_impact=float(issue.get("time_cost_impact", 0.5)),
                confidence=0.0
            )

            risk_level, confidence = self.risk_categorizer.categorize_risk(criteria)

            issue["risk_level"] = risk_level.value
            issue["confidence"] = confidence
            issue["risk_description"] = self.risk_categorizer.get_risk_description(risk_level)

            categorized_issues.append(issue)

        return categorized_issues

    def assess_document(self, pdf_path: str) -> Dict:
        """Main assessment function - processes document and generates risk assessment."""
        logger.info(f"Assessing document: {pdf_path}")

        document_info = self.document_processor.process_document(pdf_path)
        logger.info("Document processed successfully")

        search_query = f"Trademark {document_info.get('mark', '')} {document_info.get('goods_services', '')}"
        tmep_context = self.tmep_kb.search_relevant_sections(search_query, k=10)
        logger.info(f"Found {len(tmep_context)} relevant TMEP sections")

        issues = self.identify_issues(document_info, tmep_context)
        logger.info(f"Identified {len(issues)} potential issues")

        issues = self.validate_citations(issues)
        logger.info("Citations validated")

        issues = self.categorize_risks(issues)
        logger.info("Risks categorized")

        risk_order = {
            RiskLevel.HIGH.value: 0,
            RiskLevel.MEDIUM_HIGH.value: 1,
            RiskLevel.MEDIUM.value: 2,
            RiskLevel.MEDIUM_LOW.value: 3,
            RiskLevel.LOW.value: 4
        }
        issues.sort(key=lambda x: risk_order.get(x.get("risk_level", ""), 5))

        return {
            "document_info": document_info,
            "issues": issues,
            "summary": {
                "total_issues": len(issues),
                "high_risk": len([i for i in issues if i.get("risk_level") == RiskLevel.HIGH.value]),
                "medium_high_risk": len([i for i in issues if i.get("risk_level") == RiskLevel.MEDIUM_HIGH.value]),
                "medium_risk": len([i for i in issues if i.get("risk_level") == RiskLevel.MEDIUM.value]),
                "medium_low_risk": len([i for i in issues if i.get("risk_level") == RiskLevel.MEDIUM_LOW.value]),
                "low_risk": len([i for i in issues if i.get("risk_level") == RiskLevel.LOW.value])
            }
        }
