"""
Risk Categorization Framework
Defines clear criteria for categorizing trademark legal risks.
"""

from enum import Enum
from typing import Dict, List, Optional
from dataclasses import dataclass
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RiskLevel(Enum):
    """Risk level enumeration."""
    HIGH = "HIGH"
    MEDIUM_HIGH = "MEDIUM-HIGH"
    MEDIUM = "MEDIUM"
    MEDIUM_LOW = "MEDIUM-LOW"
    LOW = "LOW"


@dataclass
class RiskCriteria:
    """Criteria for risk assessment."""
    likelihood_of_rejection: float  # 0.0 to 1.0
    ease_of_overcoming: float  # 0.0 (hard) to 1.0 (easy)
    legal_precedent_strength: float  # 0.0 (weak) to 1.0 (strong)
    time_cost_impact: float  # 0.0 (low) to 1.0 (high)
    confidence: float = 0.0  # 0.0 to 1.0


class RiskCategorizer:
    """
    Categorizes trademark issues by risk level based on defined criteria.
    
    Risk Level Definitions:
    - HIGH: Very likely to result in rejection; difficult to overcome; strong precedent;
            high time/cost impact (>80% rejection likelihood)
    - MEDIUM-HIGH: Likely rejection; moderate difficulty to overcome; moderate precedent;
                   significant time/cost (60-80% rejection likelihood)
    - MEDIUM: Moderate rejection risk; can be overcome with effort; mixed precedent;
              moderate time/cost (40-60% rejection likelihood)
    - MEDIUM-LOW: Lower rejection risk; relatively easy to overcome; weak precedent;
                  low-moderate time/cost (20-40% rejection likelihood)
    - LOW: Unlikely to result in rejection; easy to overcome; weak/no precedent;
           minimal time/cost (<20% rejection likelihood)
    """
    
    def __init__(self):
        self.risk_thresholds = {
            RiskLevel.HIGH: {
                "min_likelihood": 0.80,
                "max_ease": 0.30,
                "min_precedent": 0.70,
                "min_time_cost": 0.60
            },
            RiskLevel.MEDIUM_HIGH: {
                "min_likelihood": 0.60,
                "max_ease": 0.50,
                "min_precedent": 0.50,
                "min_time_cost": 0.40
            },
            RiskLevel.MEDIUM: {
                "min_likelihood": 0.40,
                "max_ease": 0.70,
                "min_precedent": 0.30,
                "min_time_cost": 0.30
            },
            RiskLevel.MEDIUM_LOW: {
                "min_likelihood": 0.20,
                "max_ease": 0.80,
                "min_precedent": 0.20,
                "min_time_cost": 0.20
            },
            RiskLevel.LOW: {
                "min_likelihood": 0.0,
                "max_ease": 1.0,
                "min_precedent": 0.0,
                "min_time_cost": 0.0
            }
        }
    
    def categorize_risk(self, criteria: RiskCriteria):
        """
        Categorize risk based on criteria.
        Returns (risk_level, confidence_score)
        """
        # Calculate weighted risk score
        # Primary factor: likelihood of rejection
        # Secondary factors: ease of overcoming, precedent strength, time/cost
        
        primary_score = criteria.likelihood_of_rejection
        secondary_score = (
            (1 - criteria.ease_of_overcoming) * 0.3 +
            criteria.legal_precedent_strength * 0.3 +
            criteria.time_cost_impact * 0.4
        )
        
        # Combined risk score (0.0 to 1.0)
        risk_score = (primary_score * 0.7) + (secondary_score * 0.3)
        
        # Determine risk level based on thresholds
        if risk_score >= 0.80:
            level = RiskLevel.HIGH
        elif risk_score >= 0.60:
            level = RiskLevel.MEDIUM_HIGH
        elif risk_score >= 0.40:
            level = RiskLevel.MEDIUM
        elif risk_score >= 0.20:
            level = RiskLevel.MEDIUM_LOW
        else:
            level = RiskLevel.LOW
        
        # Calculate confidence based on how well criteria match the level
        confidence = self._calculate_confidence(level, criteria)
        
        return level, confidence
    
    def _calculate_confidence(self, level: RiskLevel, criteria: RiskCriteria) -> float:
        """Calculate confidence score for the risk categorization."""
        thresholds = self.risk_thresholds[level]
        
        # Check how well criteria match thresholds
        matches = 0
        total = 4
        
        if criteria.likelihood_of_rejection >= thresholds["min_likelihood"]:
            matches += 1
        if criteria.ease_of_overcoming <= thresholds["max_ease"]:
            matches += 1
        if criteria.legal_precedent_strength >= thresholds["min_precedent"]:
            matches += 1
        if criteria.time_cost_impact >= thresholds["min_time_cost"]:
            matches += 1
        
        base_confidence = matches / total
        
        # Adjust confidence based on how close values are to thresholds
        # If values are well within thresholds, increase confidence
        # If values are borderline, decrease confidence
        
        likelihood_diff = abs(criteria.likelihood_of_rejection - thresholds["min_likelihood"])
        if likelihood_diff < 0.1:  # Close to threshold
            base_confidence *= 0.9
        
        return min(1.0, base_confidence)
    
    def get_risk_description(self, level: RiskLevel) -> str:
        """Get human-readable description of risk level."""
        descriptions = {
            RiskLevel.HIGH: (
                "HIGH RISK: Very likely to result in USPTO rejection. "
                "Strong legal precedent supports the objection. "
                "Difficult to overcome and will require significant time and cost."
            ),
            RiskLevel.MEDIUM_HIGH: (
                "MEDIUM-HIGH RISK: Likely to result in USPTO rejection. "
                "Moderate legal precedent supports the objection. "
                "Moderate difficulty to overcome with significant time/cost implications."
            ),
            RiskLevel.MEDIUM: (
                "MEDIUM RISK: Moderate likelihood of USPTO rejection. "
                "Mixed legal precedent. Can be overcome with effort and moderate time/cost."
            ),
            RiskLevel.MEDIUM_LOW: (
                "MEDIUM-LOW RISK: Lower likelihood of USPTO rejection. "
                "Weak legal precedent. Relatively easy to overcome with low-moderate time/cost."
            ),
            RiskLevel.LOW: (
                "LOW RISK: Unlikely to result in USPTO rejection. "
                "Weak or no legal precedent. Easy to overcome with minimal time/cost."
            )
        }
        return descriptions.get(level, "Unknown risk level")
