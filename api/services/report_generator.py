import os
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML
from datetime import datetime
from typing import List, Dict, Any

TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "reports", "templates")

def generate_pdf_report(metrics: Dict[str, Any], findings: List[Dict[str, Any]], output_path: str = "report.pdf") -> str:
    """
    Renders the Jinja2 HTML template and converts it to a PDF using WeasyPrint.
    """
    if not os.path.exists(TEMPLATE_DIR):
        raise RuntimeError(f"Template directory not found: {TEMPLATE_DIR}")

    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR))
    template = env.get_template("report.html")
    
    app_url = os.environ.get("APP_BASE_URL", "http://localhost:5173")
    
    html_out = template.render(
        date=datetime.now().strftime("%B %d, %Y"),
        metrics=metrics,
        findings=findings,
        app_url=app_url
    )
    
    HTML(string=html_out).write_pdf(output_path)
    print(f"PDF Report successfully generated at {output_path}")
    return output_path
