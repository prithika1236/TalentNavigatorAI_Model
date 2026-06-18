import os
from pathlib import Path

from flask import Flask, Response, flash, redirect, render_template, request, session, url_for
from werkzeug.utils import secure_filename

from helper_functions import build_report_text, extract_text_from_pdf, run_agent_pipeline, summarize_text


BASE_DIR = Path(__file__).resolve().parent
UPLOAD_FOLDER = BASE_DIR / "uploads"
ROLES_CSV_PATH = BASE_DIR / "roles.csv"
ALLOWED_EXTENSIONS = {"pdf"}


app = Flask(__name__)
app.config["SECRET_KEY"] = "replace-this-secret-key-for-production"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

UPLOAD_FOLDER.mkdir(exist_ok=True)


def allowed_file(filename: str) -> bool:
    """Validate that the uploaded file has a PDF extension."""

    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze_resume():
    if "resume" not in request.files:
        flash("Please choose a PDF resume before analyzing.")
        return redirect(url_for("index"))

    file = request.files["resume"]
    if not file or file.filename == "":
        flash("No file selected. Upload a PDF resume to continue.")
        return redirect(url_for("index"))

    if not allowed_file(file.filename):
        flash("Invalid upload. TalentNavigator AI currently supports PDF resumes only.")
        return redirect(url_for("index"))

    filename = secure_filename(file.filename)
    saved_path = app.config["UPLOAD_FOLDER"] / filename

    try:
        file.save(saved_path)
        resume_text = extract_text_from_pdf(str(saved_path))
        if not resume_text.strip():
            flash("The PDF was uploaded, but no readable text could be extracted.")
            return redirect(url_for("index"))

        pipeline_output = run_agent_pipeline(resume_text, str(ROLES_CSV_PATH))
        resume_summary = summarize_text(resume_text)
        session["latest_report"] = build_report_text(
            resume_summary=resume_summary,
            extracted_skills=pipeline_output["extracted_skills"],
            top_roles=pipeline_output["top_roles"],
            ranked_roles=pipeline_output["ranked_roles"],
            best_role=pipeline_output["best_role"],
            roadmap=pipeline_output["roadmap"],
        )

        return render_template(
            "result.html",
            resume_summary=resume_summary,
            extracted_skills=pipeline_output["extracted_skills"],
            top_roles=pipeline_output["top_roles"],
            ranked_roles=pipeline_output["ranked_roles"],
            best_role=pipeline_output["best_role"],
            roadmap=pipeline_output["roadmap"],
        )
    except Exception as exc:
        flash(f"Unable to analyze this resume: {exc}")
        return redirect(url_for("index"))


@app.route("/download-report", methods=["GET"])
def download_report():
    report_text = session.get("latest_report")
    if not report_text:
        flash("No report is available yet. Upload and analyze a resume first.")
        return redirect(url_for("index"))

    return Response(
        report_text,
        mimetype="text/plain",
        headers={"Content-Disposition": "attachment; filename=TalentNavigatorAI_Report.txt"},
    )


@app.errorhandler(413)
def file_too_large(_error):
    flash("The uploaded file is too large. Please upload a PDF under 8 MB.")
    return redirect(url_for("index"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="127.0.0.1", port=port)
