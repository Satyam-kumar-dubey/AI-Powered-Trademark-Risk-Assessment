"""
Flask Web App for AI-Powered Trademark Risk Assessment
------------------------------------------------------

Simple web interface that lets attorneys upload a trademark
PDF and see a risk-categorized assessment in the browser.
"""

import os
from typing import Dict, Any

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
)
from werkzeug.utils import secure_filename

from dotenv import load_dotenv

from risk_assessor import RiskAssessor


load_dotenv()

ALLOWED_EXTENSIONS = {"pdf"}
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def create_app() -> Flask:
    app = Flask(__name__)

    # Flash messages secret
    app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")

    app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
    app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024  # 25MB limit

    # Lazy initialization of RiskAssessor
    assessor_holder: Dict[str, Any] = {"assessor": None}

    def get_assessor() -> RiskAssessor:
        if assessor_holder["assessor"] is None:
            # Using Ollama local model (no API key required)
            model_name = os.getenv("OLLAMA_MODEL", "llama3.1")
            assessor_holder["assessor"] = RiskAssessor(model_name=model_name)
        return assessor_holder["assessor"]

    @app.route("/", methods=["GET"])
    def index():
        return render_template("index.html", assessment=None, error=None)

    @app.route("/assess", methods=["POST"])
    def assess():
        if "file" not in request.files:
            flash("No file part in request.")
            return redirect(url_for("index"))

        file = request.files["file"]

        if file.filename == "":
            flash("No file selected.")
            return redirect(url_for("index"))

        if not allowed_file(file.filename):
            flash("Only PDF files are supported.")
            return redirect(url_for("index"))

        filename = secure_filename(file.filename)
        save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(save_path)

        try:
            assessor = get_assessor()
            assessment = assessor.assess_document(save_path)

            issues = assessment.get("issues", [])
            grouped: Dict[str, list] = {}
            for issue in issues:
                level = issue.get("risk_level", "UNKNOWN")
                grouped.setdefault(level, []).append(issue)

            assessment_view = {
                "document_info": assessment.get("document_info", {}),
                "summary": assessment.get("summary", {}),
                "issues_by_level": grouped,
            }

            return render_template("index.html", assessment=assessment_view, error=None)

        except Exception as exc:
            error_message = str(exc)
            return render_template("index.html", assessment=None, error=error_message)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True, use_reloader=False)
