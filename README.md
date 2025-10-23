# Mail Notifier Utility

A simple Python email utility for sending notifications from your Raspberry Pi using Apple Mail (iCloud) with app-specific passwords.

## Setup

### 1. Get an Apple App-Specific Password

1. Go to [appleid.apple.com](https://appleid.apple.com)
2. Sign in with your Apple ID
3. In the Security section, click "App-Specific Passwords"
4. Click "Generate an app-specific password"
5. Enter a label (e.g., "Raspberry Pi Mail")
6. Copy the generated password (it will look like: `xxxx-xxxx-xxxx-xxxx`)

### 2. Configure the Mail Utility

1. Copy the example configuration file:
   ```bash
   cp config.example.json config.json
   ```

2. Edit `config.json` with your details:
   ```json
   {
     "email": "your-email@icloud.com",
     "app_password": "xxxx-xxxx-xxxx-xxxx",
     "smtp_server": "smtp.mail.me.com",
     "smtp_port": 587
   }
   ```

3. Make sure `config.json` is not committed to version control:
   ```bash
   echo "config.json" >> .gitignore
   ```

## Usage

### Basic Usage

```python
from mail_utility import MailSender

# Initialize
mailer = MailSender(
    email='your-email@icloud.com',
    app_password='xxxx-xxxx-xxxx-xxxx'
)

# Send a simple email
mailer.send(
    to='recipient@example.com',
    subject='Hello',
    body='This is a test email'
)
```

### Using with Config File

```python
import json
from mail_utility import MailSender

# Load config
with open('config.json', 'r') as f:
    config = json.load(f)

# Create mailer
mailer = MailSender(
    email=config['email'],
    app_password=config['app_password']
)

# Send email
mailer.send(
    to='recipient@example.com',
    subject='Notification',
    body='Something happened!'
)
```

### Import in Other Services

Your other Python scripts can easily use this utility:

```python
from example_usage import send_notification

# Send a quick notification
send_notification(
    subject='Alert!',
    message='Important event detected'
)
```

### HTML Emails

```python
mailer.send_html(
    to='recipient@example.com',
    subject='HTML Email',
    html_body='<h1>Hello!</h1><p>This is <strong>HTML</strong></p>',
    plain_body='Hello! This is plain text'  # fallback
)
```

## Testing

Run the example script to test your configuration:

```bash
python3 example_usage.py
```

Make sure to edit the recipient email addresses in `example_usage.py` before running.

## Troubleshooting

**Authentication Error:**
- Make sure you're using an app-specific password, not your regular Apple ID password
- Verify your email address is correct
- Check that 2FA is enabled on your Apple ID

**Connection Error:**
- Verify internet connectivity on your Raspberry Pi
- Check firewall settings (port 587 needs to be open)
- Try using `smtp.mail.me.com` or `smtp.icloud.com` as the server

**Email Not Received:**
- Check spam/junk folder
- Verify the recipient email address
- Try sending to yourself first to test

## Security Notes

- Never commit `config.json` to version control
- Keep your app-specific password secure
- Rotate passwords periodically
- Use different app-specific passwords for different services
