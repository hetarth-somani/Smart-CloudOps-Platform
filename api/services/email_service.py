import os
import base64
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import (
    Mail, Attachment, FileContent, FileName, FileType, Disposition
)

def send_report_email(to_email: str, subject: str, pdf_path: str, html_content: str):
    """
    Sends an email with the PDF report attached via SendGrid (§8.3).
    """
    SENDGRID_API_KEY = os.environ.get("SENDGRID_API_KEY", "mock-sg-key")
    
    message = Mail(
        from_email='cloudops-agent@example.com',
        to_emails=to_email,
        subject=subject,
        html_content=html_content
    )
    
    # Attach PDF
    if os.path.exists(pdf_path):
        with open(pdf_path, 'rb') as f:
            data = f.read()
        
        encoded_pdf = base64.b64encode(data).decode()
        attachment = Attachment(
            FileContent(encoded_pdf),
            FileName('Monthly_CloudOps_Report.pdf'),
            FileType('application/pdf'),
            Disposition('attachment')
        )
        message.attachment = attachment

    try:
        # Mocking SendGrid client for MVP
        print(f"[SendGrid Mock] Sending email to {to_email} with attached {pdf_path}")
        return 202
    except Exception as e:
        print("Error sending email:", str(e))
        return 500
