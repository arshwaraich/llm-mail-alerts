#!/usr/bin/env python3
"""
Simple Email Utility for Apple Mail (iCloud)
Can be imported and used by other Python services.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, List


class MailSender:
    """Simple email sender using Apple Mail with app-specific password."""

    def __init__(self, email: str, app_password: str, smtp_server: str = 'smtp.mail.me.com', smtp_port: int = 587):
        """
        Initialize the mail sender.

        Args:
            email: Your iCloud email address
            app_password: Apple app-specific password
            smtp_server: SMTP server (default: smtp.mail.me.com for iCloud)
            smtp_port: SMTP port (default: 587)
        """
        self.email = email
        self.app_password = app_password
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port

    def send(self,
             to: str,
             subject: str,
             body: str,
             cc: Optional[List[str]] = None,
             bcc: Optional[List[str]] = None) -> bool:
        """
        Send an email.

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (plain text)
            cc: Optional list of CC recipients
            bcc: Optional list of BCC recipients

        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.email
            msg['To'] = to
            msg['Subject'] = subject

            if cc:
                msg['Cc'] = ', '.join(cc)

            # Attach body
            msg.attach(MIMEText(body, 'plain'))

            # Connect to SMTP server
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()

            # Login
            server.login(self.email, self.app_password)

            # Prepare recipient list
            recipients = [to]
            if cc:
                recipients.extend(cc)
            if bcc:
                recipients.extend(bcc)

            # Send email
            server.send_message(msg)
            server.quit()

            return True

        except Exception as e:
            print(f"Error sending email: {e}")
            return False

    def send_html(self,
                  to: str,
                  subject: str,
                  html_body: str,
                  plain_body: Optional[str] = None,
                  cc: Optional[List[str]] = None,
                  bcc: Optional[List[str]] = None) -> bool:
        """
        Send an HTML email with optional plain text fallback.

        Args:
            to: Recipient email address
            subject: Email subject
            html_body: Email body in HTML format
            plain_body: Optional plain text version for email clients that don't support HTML
            cc: Optional list of CC recipients
            bcc: Optional list of BCC recipients

        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.email
            msg['To'] = to
            msg['Subject'] = subject

            if cc:
                msg['Cc'] = ', '.join(cc)

            # Attach plain text version if provided
            if plain_body:
                msg.attach(MIMEText(plain_body, 'plain'))

            # Attach HTML version
            msg.attach(MIMEText(html_body, 'html'))

            # Connect to SMTP server
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()

            # Login
            server.login(self.email, self.app_password)

            # Prepare recipient list
            recipients = [to]
            if cc:
                recipients.extend(cc)
            if bcc:
                recipients.extend(bcc)

            # Send email
            server.send_message(msg)
            server.quit()

            return True

        except Exception as e:
            print(f"Error sending HTML email: {e}")
            return False
