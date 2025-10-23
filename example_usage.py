#!/usr/bin/env python3
"""
Example usage of the mail_utility module.
"""

import json
from mail_utility import MailSender


def send_simple_email():
    """Example: Send a simple plain text email."""
    # Load configuration
    with open('config.json', 'r') as f:
        config = json.load(f)

    # Create mail sender
    mailer = MailSender(
        email=config['email'],
        app_password=config['app_password']
    )

    # Send email
    success = mailer.send(
        to='recipient@example.com',
        subject='Test Email from Raspberry Pi',
        body='This is a test email sent from my Raspberry Pi using Python!'
    )

    if success:
        print("Email sent successfully!")
    else:
        print("Failed to send email.")


def send_html_email():
    """Example: Send an HTML formatted email."""
    # Load configuration
    with open('config.json', 'r') as f:
        config = json.load(f)

    # Create mail sender
    mailer = MailSender(
        email=config['email'],
        app_password=config['app_password']
    )

    # HTML content
    html_body = """
    <html>
      <body>
        <h1>Hello from Raspberry Pi!</h1>
        <p>This is an <strong>HTML formatted</strong> email.</p>
        <ul>
          <li>Item 1</li>
          <li>Item 2</li>
          <li>Item 3</li>
        </ul>
      </body>
    </html>
    """

    plain_body = "Hello from Raspberry Pi! This is a plain text version."

    # Send email
    success = mailer.send_html(
        to='recipient@example.com',
        subject='HTML Test Email',
        html_body=html_body,
        plain_body=plain_body
    )

    if success:
        print("HTML email sent successfully!")
    else:
        print("Failed to send HTML email.")


def send_notification(subject, message):
    """
    Simple notification function that other services can import and use.

    Args:
        subject: Email subject
        message: Email body text
    """
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)

        mailer = MailSender(
            email=config['email'],
            app_password=config['app_password']
        )

        # Send to yourself by default
        return mailer.send(
            to=config['email'],
            subject=subject,
            body=message
        )
    except Exception as e:
        print(f"Error sending notification: {e}")
        return False


if __name__ == "__main__":
    # Run examples
    print("Sending simple email...")
    send_simple_email()

    print("\nSending HTML email...")
    send_html_email()

    print("\nSending notification...")
    send_notification(
        subject="Test Notification",
        message="This is a test notification from your Raspberry Pi!"
    )
