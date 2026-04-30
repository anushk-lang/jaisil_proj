import smtplib
import os
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger(__name__)


def _get_config():
    return {
        "host": os.environ.get("SMTP_HOST"),
        "port": int(os.environ.get("SMTP_PORT", "587")),
        "user": os.environ.get("SMTP_USER"),
        "password": os.environ.get("SMTP_PASSWORD"),
        "sales_email": os.environ.get("SALES_EMAIL"),
    }


def _send_email(subject: str, html_body: str):
    """Send email to sales@lumibright.co.uk via Gmail SMTP."""
    cfg = _get_config()
    if not all([cfg["host"], cfg["user"], cfg["password"], cfg["sales_email"]]):
        logger.error("SMTP not configured, skipping email")
        return False
    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = f"Lumibright Website <{cfg['user']}>"
        msg["To"] = cfg["sales_email"]
        msg["Subject"] = subject
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(cfg["host"], cfg["port"], timeout=10) as server:
            server.starttls()
            server.login(cfg["user"], cfg["password"])
            server.sendmail(cfg["user"], cfg["sales_email"], msg.as_string())

        logger.info(f"Email sent to {cfg['sales_email']}: {subject}")
        return True
    except Exception as e:
        logger.error(f"Email send failed: {e}")
        return False


def send_brochure_request_email(data: dict):
    """Notify sales about a new brochure/catalogue request."""
    subject = f"New Brochure Request — {data.get('brochure_title', 'Unknown')}"
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto">
      <h2 style="color:#1a1a1a;border-bottom:2px solid #f59e0b;padding-bottom:8px">
        New Brochure Request
      </h2>
      <table style="width:100%;border-collapse:collapse;margin-top:16px">
        <tr><td style="padding:8px 12px;font-weight:bold;color:#555;width:140px">Brochure</td>
            <td style="padding:8px 12px">{data.get('brochure_title', '-')}</td></tr>
        <tr style="background:#f9f9f9"><td style="padding:8px 12px;font-weight:bold;color:#555">Type</td>
            <td style="padding:8px 12px">{data.get('brochure_type', '-')}</td></tr>
        <tr><td style="padding:8px 12px;font-weight:bold;color:#555">Name</td>
            <td style="padding:8px 12px">{data.get('name', '-')}</td></tr>
        <tr style="background:#f9f9f9"><td style="padding:8px 12px;font-weight:bold;color:#555">Email</td>
            <td style="padding:8px 12px">{data.get('email', '-')}</td></tr>
        <tr><td style="padding:8px 12px;font-weight:bold;color:#555">Company</td>
            <td style="padding:8px 12px">{data.get('company', '-') or '-'}</td></tr>
        <tr style="background:#f9f9f9"><td style="padding:8px 12px;font-weight:bold;color:#555">Phone</td>
            <td style="padding:8px 12px">{data.get('phone', '-') or '-'}</td></tr>
        <tr><td style="padding:8px 12px;font-weight:bold;color:#555">Message</td>
            <td style="padding:8px 12px">{data.get('message', '-') or '-'}</td></tr>
      </table>
      <p style="color:#888;font-size:12px;margin-top:24px">Sent from lumibright.co.uk</p>
    </div>
    """
    _send_email(subject, html)


def send_project_quote_email(data: dict):
    """Notify sales about a new project lighting quote request."""
    families = ", ".join(data.get("tagged_families", [])) or "-"
    categories = ", ".join(data.get("lighting_categories", [])) or "-"
    subject = f"New Project Quote — {data.get('project_name', 'Unknown')}"
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto">
      <h2 style="color:#1a1a1a;border-bottom:2px solid #f59e0b;padding-bottom:8px">
        New Project Lighting Quote Request
      </h2>
      <table style="width:100%;border-collapse:collapse;margin-top:16px">
        <tr><td style="padding:8px 12px;font-weight:bold;color:#555;width:140px">Project</td>
            <td style="padding:8px 12px">{data.get('project_name', '-')}</td></tr>
        <tr style="background:#f9f9f9"><td style="padding:8px 12px;font-weight:bold;color:#555">Application</td>
            <td style="padding:8px 12px">{data.get('application', '-')}</td></tr>
        <tr><td style="padding:8px 12px;font-weight:bold;color:#555">Tagged Families</td>
            <td style="padding:8px 12px">{families}</td></tr>
        <tr style="background:#f9f9f9"><td style="padding:8px 12px;font-weight:bold;color:#555">Lighting Categories</td>
            <td style="padding:8px 12px">{categories}</td></tr>
        <tr><td style="padding:8px 12px;font-weight:bold;color:#555">Name</td>
            <td style="padding:8px 12px">{data.get('name', '-')}</td></tr>
        <tr style="background:#f9f9f9"><td style="padding:8px 12px;font-weight:bold;color:#555">Email</td>
            <td style="padding:8px 12px">{data.get('email', '-')}</td></tr>
        <tr><td style="padding:8px 12px;font-weight:bold;color:#555">Company</td>
            <td style="padding:8px 12px">{data.get('company', '-') or '-'}</td></tr>
        <tr style="background:#f9f9f9"><td style="padding:8px 12px;font-weight:bold;color:#555">Phone</td>
            <td style="padding:8px 12px">{data.get('phone', '-') or '-'}</td></tr>
        <tr><td style="padding:8px 12px;font-weight:bold;color:#555">Message</td>
            <td style="padding:8px 12px">{data.get('message', '-') or '-'}</td></tr>
      </table>
      <p style="color:#888;font-size:12px;margin-top:24px">Sent from lumibright.co.uk</p>
    </div>
    """
    _send_email(subject, html)


def send_aura_lead_email(data: dict):
    """Notify sales about a new AURA AI chat lead capture."""
    subject = f"New AURA Lead — {data.get('name') or data.get('email', 'Unknown')}"
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto">
      <h2 style="color:#1a1a1a;border-bottom:2px solid #f59e0b;padding-bottom:8px">
        New Lead from AURA AI Chat
      </h2>
      <table style="width:100%;border-collapse:collapse;margin-top:16px">
        <tr><td style="padding:8px 12px;font-weight:bold;color:#555;width:140px">Name</td>
            <td style="padding:8px 12px">{data.get('name', '-') or '-'}</td></tr>
        <tr style="background:#f9f9f9"><td style="padding:8px 12px;font-weight:bold;color:#555">Email</td>
            <td style="padding:8px 12px">{data.get('email', '-')}</td></tr>
        <tr><td style="padding:8px 12px;font-weight:bold;color:#555">Phone</td>
            <td style="padding:8px 12px">{data.get('phone', '-') or '-'}</td></tr>
        <tr style="background:#f9f9f9"><td style="padding:8px 12px;font-weight:bold;color:#555">Company</td>
            <td style="padding:8px 12px">{data.get('company', '-') or '-'}</td></tr>
        <tr><td style="padding:8px 12px;font-weight:bold;color:#555">User Type</td>
            <td style="padding:8px 12px">{data.get('user_type', '-') or '-'}</td></tr>
        <tr style="background:#f9f9f9"><td style="padding:8px 12px;font-weight:bold;color:#555">Source</td>
            <td style="padding:8px 12px">{data.get('source', 'AURA AI Chat')}</td></tr>
      </table>
      <p style="color:#888;font-size:12px;margin-top:24px">Sent from lumibright.co.uk — AURA AI</p>
    </div>
    """
    _send_email(subject, html)
