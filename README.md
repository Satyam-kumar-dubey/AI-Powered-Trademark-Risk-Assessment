# AI-Powered Trademark Risk Assessment System

An intelligent system that analyzes trademark applications against TMEP (Trademark Manual of Examining Procedure) guidelines and provides risk-categorized assessments with specific legal citations.

## Features

- **Document Processing:** Extracts and analyzes trademark application documents from PDFs
- **TMEP Knowledge Base:** Searchable vector database of TMEP guidelines for accurate citation retrieval
- **AI-Powered Analysis:** Uses LLMs to identify potential legal issues
- **Risk Categorization:** Categorizes issues by risk level (HIGH, MEDIUM-HIGH, MEDIUM, MEDIUM-LOW, LOW)
- **Citation Validation:** Validates TMEP citations against knowledge base to prevent hallucinations
- **Structured Reports:** Generates detailed assessment reports in multiple formats (text, markdown, JSON)
- **Confidence Scoring:** Provides confidence scores for each risk assessment

## System Architecture

```
┌─────────────────┐
│  PDF Document   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Document        │
│ Processor       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────────┐
│  Risk Assessor  │────▶│  TMEP Knowledge  │
│                 │     │  Base (Vector DB)│
└────────┬────────┘     └──────────────────┘
         │
         ▼
┌─────────────────┐
│ Risk            │
│ Categorizer     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Report          │
│ Generator       │
└─────────────────┘
```

## Installation

### Prerequisites

- Python 3.8 or higher
- [Ollama](https://ollama.com) installed and running (for the local LLM)
  - Recommended model: `llama3.1`
- Internet access the first time to download the TMEP embedding model (`all-MiniLM-L6-v2` from Hugging Face)

### Setup

1. **Clone or download this repository**

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Pull the Ollama model (once):**
   ```bash
   ollama pull llama3.1
   ```

4. **Build TMEP knowledge base (once):**
   ```bash
   python build_knowledge_base.py
   ```
   
   Note: The current implementation includes a sample TMEP text. For production use, you should:
   - Scrape the full TMEP from https://tmep.uspto.gov/RDMS/TMEP/current
   - Or use official TMEP downloads from USPTO
   - Or integrate with a TMEP API if available

## Usage

### Basic Usage (CLI)

```bash
python main.py path/to/trademark_document.pdf
```

### Advanced Usage (CLI)

```bash
# Generate markdown report
python main.py document.pdf -o report.md -f markdown

# Generate JSON report
python main.py document.pdf -o report.json -f json

# Use specific local Ollama model
python main.py document.pdf -m llama3.1
```

### Command Line Options

- `document`: Path to trademark document (PDF) - **Required**
- `--output, -o`: Output file path (default: `risk_assessment_report.txt`)
- `--format, -f`: Output format - `text`, `markdown`, or `json` (default: `text`)
- `--model, -m`: Ollama model name to use (default: `llama3.1`)

### Web App Usage

```bash
python app.py
```

Then open `http://localhost:8000` in your browser, upload a trademark PDF, and view the risk‑categorized assessment.

## Output Format

The system generates structured reports with:

1. **Document Information:** Mark, goods/services, class, applicant, etc.
2. **Risk Summary:** Count of issues by risk level
3. **Detailed Assessment:** For each issue:
   - Issue description
   - Risk level (HIGH/MEDIUM-HIGH/MEDIUM/MEDIUM-LOW/LOW)
   - TMEP citations
   - Confidence score
   - Reasoning
   - Assessment factors (likelihood of rejection, ease of overcoming, etc.)

### Example Output

```
RISK CATEGORY: HIGH
Issue: Likelihood of Confusion with Reg. No. 1234567
TMEP Citation(s): §1207.01, §1207.02
Confidence: 85%
Reasoning: The mark is highly similar to an existing registered mark...
Risk Description: HIGH RISK: Very likely to result in USPTO rejection...
Assessment Factors:
  - Likelihood of Rejection: 85.0%
  - Ease of Overcoming: 25.0%
  - Legal Precedent Strength: 80.0%
  - Time/Cost Impact: 70.0%
```

## Risk Categorization Framework

See [methodology.md](methodology.md) for detailed explanation of the risk categorization framework.

### Risk Levels

- **HIGH:** ≥80% rejection likelihood, difficult to overcome, strong precedent
- **MEDIUM-HIGH:** 60-80% rejection likelihood, moderate difficulty
- **MEDIUM:** 40-60% rejection likelihood, can be overcome with effort
- **MEDIUM-LOW:** 20-40% rejection likelihood, relatively easy to overcome
- **LOW:** <20% rejection likelihood, easy to overcome

## Project Structure

```
Docu3Cu/
├── app.py                    # Flask web app (upload PDF, view assessment)
├── main.py                   # CLI entry point
├── process_sample.py         # Run assessment on sample document
├── document_processor.py     # PDF extraction and processing
├── tmep_knowledge_base.py    # Vector database for TMEP guidelines
├── risk_categorization.py    # Risk categorization framework
├── risk_assessor.py          # Main assessment engine (Ollama + TMEP KB)
├── report_generator.py       # Report generation
├── tmep_scraper.py          # TMEP content scraper / sample text
├── build_knowledge_base.py  # Script to build knowledge base
├── templates/               # HTML templates for web app
├── requirements.txt         # Python dependencies
├── methodology.md           # Risk categorization methodology
├── PRESENTATION.md          # Slide content
├── ARCHITECTURE.md          # Detailed architecture
└── tmep_db/                 # Vector database (created after build)

## Key Design Decisions

### 1. Vector Database for TMEP
- **Why:** Enables semantic search of TMEP guidelines
- **Technology:** ChromaDB with Hugging Face `all-MiniLM-L6-v2` embeddings
- **Benefit:** Accurate citation retrieval and validation

### 2. Multi-Factor Risk Assessment
- **Why:** Single-factor assessment is unreliable
- **Approach:** Weighted combination of 4 factors
- **Benefit:** More accurate and defensible risk categorization

### 3. Citation Validation
- **Why:** LLMs can hallucinate citations
- **Approach:** Validate all citations against knowledge base
- **Benefit:** Prevents false citations, flags unverified ones

### 4. Confidence Scoring
- **Why:** Not all assessments are equally reliable
- **Approach:** Calculate confidence based on criteria matching
- **Benefit:** Helps attorneys prioritize review

### 5. Structured Output
- **Why:** Attorneys need actionable, verifiable assessments
- **Approach:** Structured reports with citations and reasoning
- **Benefit:** Easy to review, verify, and act upon

## Limitations

1. **TMEP Coverage:** Knowledge base completeness depends on source data
2. **LLM Limitations:** May miss nuanced issues or generate incorrect assessments
3. **Subjective Factors:** Some risk factors require legal judgment
4. **Case Context:** May not capture all case-specific nuances

## Validation and Verification

### For Attorneys

To verify an AI assessment:

1. **Check Citations:** Verify TMEP citations are accurate and relevant
2. **Review Reasoning:** Ensure reasoning is sound and complete
3. **Validate Risk Level:** Compare against your own assessment
4. **Check Confidence:** Low confidence scores indicate uncertainty
5. **Review Factors:** Examine individual assessment factors

### Escalation Criteria

Escalate to human review when:
- HIGH risk issues identified
- Unverified citations
- Confidence < 50%
- Conflicting assessments
- Complex cases (>5 issues)

## Future Enhancements

- [ ] Full TMEP scraping/integration
- [ ] Historical case database integration
- [ ] Multi-model ensemble for better accuracy
- [ ] Attorney feedback loop for continuous improvement
- [ ] Batch processing capabilities
- [ ] Integration with trademark databases (TSDR)

## Contributing

This is a legal technology tool. Contributions should:
- Maintain accuracy and reliability
- Include validation and testing
- Document methodology changes
- Consider legal and ethical implications

## License

This project is provided for educational and research purposes. Use in legal practice should be done with appropriate attorney oversight and validation.

## Disclaimer

This system is a tool to assist attorneys, not replace their judgment. All assessments should be reviewed by qualified trademark attorneys before making legal decisions. The system does not provide legal advice.

## Contact

For questions or issues, please refer to the methodology document or consult with trademark attorneys.
