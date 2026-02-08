"""
Document Processing Module
Extracts and processes trademark application documents from PDF files.
"""

import re
from typing import Dict, List, Optional
from pypdf import PdfReader
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Processes trademark documents and extracts key information."""
    
    def __init__(self):
        self.extracted_data = {}
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract all text from a PDF file."""
        try:
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            raise
    
    def extract_trademark_info(self, text: str) -> Dict[str, Optional[str]]:
        """Extract key trademark information from document text."""
        info = {
            "mark": None,
            "goods_services": None,
            "class": None,
            "applicant": None,
            "serial_number": None,
            "filing_date": None,
            "basis": None,
            "description": None,
            "full_text": text
        }
        
        # Extract mark (common patterns)
        mark_patterns = [
            r'Mark:\s*([^\n]+)',
            r'Trademark:\s*([^\n]+)',
            r'Mark Text:\s*([^\n]+)',
            r'Word Mark:\s*([^\n]+)'
        ]
        for pattern in mark_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info["mark"] = match.group(1).strip()
                break
        
        # Extract goods/services
        gs_patterns = [
            r'Goods and Services:\s*([^\n]+(?:\n(?!\n)[^\n]+)*)',
            r'Goods/Services:\s*([^\n]+(?:\n(?!\n)[^\n]+)*)',
            r'Class\s+\d+:\s*([^\n]+(?:\n(?!\n)[^\n]+)*)'
        ]
        for pattern in gs_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                info["goods_services"] = match.group(1).strip()
                break
        
        # Extract class number
        class_match = re.search(r'Class\s+(\d+)', text, re.IGNORECASE)
        if class_match:
            info["class"] = class_match.group(1)
        
        # Extract applicant
        applicant_patterns = [
            r'Applicant:\s*([^\n]+)',
            r'Owner:\s*([^\n]+)',
            r'Registrant:\s*([^\n]+)'
        ]
        for pattern in applicant_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info["applicant"] = match.group(1).strip()
                break
        
        # Extract serial number
        serial_match = re.search(r'Serial\s+Number[:\s]+(\d+)', text, re.IGNORECASE)
        if serial_match:
            info["serial_number"] = serial_match.group(1)
        
        # Extract filing date
        date_match = re.search(r'Filing\s+Date[:\s]+([\d/]+)', text, re.IGNORECASE)
        if date_match:
            info["filing_date"] = date_match.group(1)
        
        # Extract basis
        basis_match = re.search(r'Basis[:\s]+([^\n]+)', text, re.IGNORECASE)
        if basis_match:
            info["basis"] = basis_match.group(1).strip()
        
        return info
    
    def process_document(self, pdf_path: str) -> Dict:
        """Process a trademark document and return structured data."""
        logger.info(f"Processing document: {pdf_path}")
        text = self.extract_text_from_pdf(pdf_path)
        info = self.extract_trademark_info(text)
        return info
