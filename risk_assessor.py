"""
AI-Powered Risk Assessment Engine
Analyzes trademark documents and identifies legal risks with TMEP citations.
"""

import os
from typing import List, Dict, Optional
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
# Removed unused imports
import json
import re
import logging

from document_processor import DocumentProcessor
from tmep_knowledge_base import TMEPKnowledgeBase
from risk_categorization import RiskCategorizer, RiskLevel, RiskCriteria

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RiskAssessor:
    """Main risk assessment engine."""
    
    def __init__(self, api_key: Optional[str] = None, model_name: str = "gpt-4-turbo-preview"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=0.1,  # Low temperature for more consistent, factual output
            openai_api_key=self.api_key
        )
        self.document_processor = DocumentProcessor()
        self.tmep_kb = TMEPKnowledgeBase(api_key=self.api_key)
        self.risk_categorizer = RiskCategorizer()
        
        # Try to load existing knowledge base
        try:
            self.tmep_kb.load_knowledge_base()
        except:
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
            Return your analysis as a JSON array of issues."""),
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
        document_text = document_info.get("full_text", "")[:5000]  # Limit text length
        
        # Format TMEP context
        tmep_context_str = "\n\n".join([
            f"Section: {', '.join(r.get('citations', []))}\nContent: {r['content'][:500]}"
            for r in tmep_context[:5]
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
            content = response.content
            
            # Extract JSON from response
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                issues = json.loads(json_match.group(0))
            else:
                # Try to parse entire response as JSON
                issues = json.loads(content)
            
            return issues if isinstance(issues, list) else []
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.error(f"Response content: {content[:500]}")
            return []
        except Exception as e:
            logger.error(f"Error identifying issues: {e}")
            return []
    
    def validate_citations(self, issues: List[Dict]) -> List[Dict]:
        """Validate TMEP citations against knowledge base."""
        validated_issues = []
        
        for issue in issues:
            citations = issue.get("tmep_citations", [])
            validated_citations = []
            
            for citation in citations:
                # Clean citation format
                citation = citation.replace("§", "").strip()
                
                # Validate against knowledge base
                if self.tmep_kb.validate_citation(citation):
                    validated_citations.append(citation)
                else:
                    logger.warning(f"Citation {citation} not validated. Keeping but flagging.")
                    validated_citations.append(f"{citation} (unverified)")
            
            issue["tmep_citations"] = validated_citations
            issue["citation_validation_status"] = "validated" if validated_citations else "unverified"
            validated_issues.append(issue)
        
        return validated_issues
    
    def categorize_risks(self, issues: List[Dict]) -> List[Dict]:
        """Categorize each issue by risk level."""
        categorized_issues = []
        
        for issue in issues:
            # Create RiskCriteria from issue data
            criteria = RiskCriteria(
                likelihood_of_rejection=float(issue.get("likelihood_of_rejection", 0.5)),
                ease_of_overcoming=float(issue.get("ease_of_overcoming", 0.5)),
                legal_precedent_strength=float(issue.get("legal_precedent_strength", 0.5)),
                time_cost_impact=float(issue.get("time_cost_impact", 0.5)),
                confidence=0.0  # Will be calculated
            )
            
            # Categorize risk
            risk_level, confidence = self.risk_categorizer.categorize_risk(criteria)
            
            issue["risk_level"] = risk_level.value
            issue["confidence"] = confidence
            issue["risk_description"] = self.risk_categorizer.get_risk_description(risk_level)
            
            categorized_issues.append(issue)
        
        return categorized_issues
    
    def assess_document(self, pdf_path: str) -> Dict:
        """Main assessment function - processes document and generates risk assessment."""
        logger.info(f"Assessing document: {pdf_path}")
        
        # Process document
        document_info = self.document_processor.process_document(pdf_path)
        logger.info("Document processed successfully")
        
        # Search TMEP for relevant sections
        search_query = f"Trademark {document_info.get('mark', '')} {document_info.get('goods_services', '')}"
        tmep_context = self.tmep_kb.search_relevant_sections(search_query, k=10)
        logger.info(f"Found {len(tmep_context)} relevant TMEP sections")
        
        # Identify issues using LLM
        issues = self.identify_issues(document_info, tmep_context)
        logger.info(f"Identified {len(issues)} potential issues")
        
        # Validate citations
        issues = self.validate_citations(issues)
        logger.info("Citations validated")
        
        # Categorize risks
        issues = self.categorize_risks(issues)
        logger.info("Risks categorized")
        
        # Sort issues by risk level (HIGH to LOW)
        risk_order = {
            RiskLevel.HIGH.value: 0,
            RiskLevel.MEDIUM_HIGH.value: 1,
            RiskLevel.MEDIUM.value: 2,
            RiskLevel.MEDIUM_LOW.value: 3,
            RiskLevel.LOW.value: 4
        }
        issues.sort(key=lambda x: risk_order.get(x["risk_level"], 5))
        
        return {
            "document_info": document_info,
            "issues": issues,
            "summary": {
                "total_issues": len(issues),
                "high_risk": len([i for i in issues if i["risk_level"] == RiskLevel.HIGH.value]),
                "medium_high_risk": len([i for i in issues if i["risk_level"] == RiskLevel.MEDIUM_HIGH.value]),
                "medium_risk": len([i for i in issues if i["risk_level"] == RiskLevel.MEDIUM.value]),
                "medium_low_risk": len([i for i in issues if i["risk_level"] == RiskLevel.MEDIUM_LOW.value]),
                "low_risk": len([i for i in issues if i["risk_level"] == RiskLevel.LOW.value])
            }
        }
