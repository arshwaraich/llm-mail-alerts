# Mail Notifier with AI Question Answering

A Python utility that combines email notifications with AI-powered question answering. Ask questions about current events, weather, sports, or anything else, and get email notifications based on the answers. Perfect for running on a Raspberry Pi or any server for daily automated checks.

## Features

- **Email Notifications**: Send emails using Apple Mail (iCloud) with app-specific passwords
- **AI Question Answering**: Uses Groq LLM and web search (DuckDuckGo) to answer questions
- **URL Content Fetching**: Reads actual webpage content for accurate answers
- **Daily Automation**: Run questions daily via cron/launchd/systemd
- **Flexible Notifications**: Get notified only when answers are "yes", "no", or always
- **Easy Configuration**: Single JSON config file for everything

## Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 2. Get Required API Keys

#### Apple App-Specific Password

1. Go to [appleid.apple.com](https://appleid.apple.com)
2. Sign in with your Apple ID
3. In the Security section, click "App-Specific Passwords"
4. Click "Generate an app-specific password"
5. Enter a label (e.g., "Mail Notifier")
6. Copy the generated password (format: `xxxx-xxxx-xxxx-xxxx`)

#### Groq API Key

1. Go to [console.groq.com](https://console.groq.com)
2. Sign up or log in
3. Navigate to API Keys
4. Create a new API key
5. Copy the key (format: `gsk_...`)

### 3. Configure

Copy the example config and edit it:

```bash
cp config.example.json config.json
```

Edit `config.json` with your details:

```json
{
  "email": "your-email@icloud.com",
  "app_password": "xxxx-xxxx-xxxx-xxxx",
  "smtp_server": "smtp.mail.me.com",
  "smtp_port": 587,
  "groq_api_key": "gsk_your_groq_api_key_here",
  "questions": [
    {
      "question": "Are the Blue Jays and the Dodgers having a decider match today?",
      "enabled": true,
      "notify_on": "yes"
    },
    {
      "question": "Is it going to rain in Toronto today?",
      "enabled": true,
      "notify_on": "yes"
    }
  ]
}
```

**Question Configuration:**
- `question`: The question to ask the AI
- `enabled`: Set to `true` to run this question, `false` to skip
- `notify_on`: When to send email:
  - `"yes"` - Only notify if answer is yes
  - `"no"` - Only notify if answer is no
  - `"always"` - Always send notification

### 4. Test It

```bash
source .venv/bin/activate
python daily_runner.py
```

You should see each question being processed, web searches performed, and notifications sent when appropriate.

## Usage

### Daily Runner Script

The main script that processes all your questions:

```bash
# Run with default config
python daily_runner.py

# Use custom config file
python daily_runner.py --config my_config.json

# Quiet mode (minimal output)
python daily_runner.py --quiet

# View help
python daily_runner.py --help
```

### Question Answerer (Standalone)

Use the question answerer directly in your Python code:

```python
from question_answerer import QuestionAnswerer, load_config

config = load_config()
qa = QuestionAnswerer(
    groq_api_key=config['groq_api_key'],
    fetch_urls=True,  # Enable URL content fetching
    max_urls=3        # Number of URLs to fetch content from
)

answer = qa.answer_question("Is Python 3.13 released?")
print(answer)
# Output: {
#   "boolean_answer": "yes",
#   "reasoning": "Python 3.13 was released on October 7, 2024..."
# }
```

### Mail Utility (Standalone)

Send emails directly from your Python scripts:

```python
from example_usage import send_notification

send_notification(
    subject="Alert!",
    message="Something important happened"
)
```

Or use the full MailSender class:

```python
from mail_utility import MailSender
import json

with open('config.json') as f:
    config = json.load(f)

mailer = MailSender(
    email=config['email'],
    app_password=config['app_password']
)

mailer.send(
    to='recipient@example.com',
    subject='Hello',
    body='This is a test email'
)
```

## Setting Up Daily Automation

### Option 1: Using Cron (Linux/Mac)

1. Make the script executable:
```bash
chmod +x daily_runner.py
```

2. Create logs directory:
```bash
mkdir -p logs
```

3. Edit your crontab:
```bash
crontab -e
```

4. Add a line to run daily at 9 AM (adjust path as needed):
```bash
0 9 * * * cd /path/to/MailNotifier && source .venv/bin/activate && python daily_runner.py >> logs/daily_runner.log 2>&1
```

### Option 2: Using launchd (macOS)

1. Create a plist file at `~/Library/LaunchAgents/com.mailnotifier.dailyrunner.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.mailnotifier.dailyrunner</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/MailNotifier/.venv/bin/python</string>
        <string>/path/to/MailNotifier/daily_runner.py</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>9</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    <key>WorkingDirectory</key>
    <string>/path/to/MailNotifier</string>
    <key>StandardOutPath</key>
    <string>/path/to/MailNotifier/logs/daily_runner.log</string>
    <key>StandardErrorPath</key>
    <string>/path/to/MailNotifier/logs/daily_runner.error.log</string>
</dict>
</plist>
```

2. Load the launch agent:
```bash
mkdir -p logs
launchctl load ~/Library/LaunchAgents/com.mailnotifier.dailyrunner.plist
```

3. Check if it's running:
```bash
launchctl list | grep dailyrunner
```

### Option 3: systemd Timer (Raspberry Pi/Linux)

1. Create `/etc/systemd/system/dailyrunner.service`:
```ini
[Unit]
Description=Daily Question Runner
After=network.target

[Service]
Type=oneshot
User=pi
WorkingDirectory=/home/pi/MailNotifier
ExecStart=/home/pi/MailNotifier/.venv/bin/python /home/pi/MailNotifier/daily_runner.py
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

2. Create `/etc/systemd/system/dailyrunner.timer`:
```ini
[Unit]
Description=Run Daily Question Runner at 9 AM

[Timer]
OnCalendar=*-*-* 09:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

3. Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable dailyrunner.timer
sudo systemctl start dailyrunner.timer
sudo systemctl list-timers  # Check status
```

## Project Structure

```
MailNotifier/
├── .venv/                      # Virtual environment (not in git)
├── logs/                       # Log files (not in git)
├── config.json                 # Your config (not in git)
├── config.example.json         # Example config template
├── daily_runner.py             # Main script for daily automation
├── question_answerer.py        # AI question answering module
├── mail_utility.py             # Email sending module
├── example_usage.py            # Email utility examples
├── requirements.txt            # Python dependencies
├── .gitignore                  # Git ignore rules
└── README.md                   # This file
```

## How It Works

1. **Daily Runner** reads questions from `config.json`
2. For each enabled question:
   - **Web Search**: Searches DuckDuckGo for current information
   - **Content Fetching**: Reads actual content from top URLs
   - **AI Analysis**: Groq LLM analyzes the content and answers the question
   - **Notification**: Sends email if conditions match (`notify_on` setting)

## Example Questions

- **Sports**: "Are the [Team A] and [Team B] playing today?"
- **Weather**: "Is it going to rain in [City] today?"
- **News**: "Did [Company] announce any new products today?"
- **Tech**: "Has [Software] version X been released?"
- **Stocks**: "Is [Stock] up more than 5% today?"
- **Events**: "Is [Event Name] happening today?"

## Viewing Logs

```bash
# View latest log
tail -f logs/daily_runner.log

# View errors
tail -f logs/daily_runner.error.log

# View systemd logs (if using systemd)
sudo journalctl -u dailyrunner.service -f
```

## Troubleshooting

### Email Issues

- **Authentication Error**: Use app-specific password, not regular password
- **Connection Error**: Check firewall, ensure port 587 is open
- **Email Not Received**: Check spam folder, verify recipient address

### API Issues

- **Groq API Error**: Verify API key is valid at console.groq.com
- **Rate Limiting**: Groq has generous free tier limits, but check your usage
- **Web Search Failing**: DuckDuckGo may temporarily rate limit, try again later

### Automation Issues

- **Cron Not Running**: Check cron logs (`/var/log/syslog` or `journalctl`)
- **Wrong Python**: Ensure cron uses the virtual environment Python
- **Path Issues**: Use absolute paths in cron jobs
- **Permissions**: Ensure script is executable (`chmod +x daily_runner.py`)

## Security Notes

- Never commit `config.json` to version control (it's in `.gitignore`)
- Keep your app-specific password and API keys secure
- Rotate passwords and API keys periodically
- Use different app-specific passwords for different services
- Monitor your Groq API usage regularly

## Advanced Usage

### Custom Notification Logic

Edit [daily_runner.py](daily_runner.py:38-48) to customize when notifications are sent:

```python
def should_notify(self, answer: str, notify_on: str) -> bool:
    # Add custom logic here
    if notify_on == "custom":
        # Your custom condition
        return some_condition
    return default_logic
```

### Multiple Configs

Run different question sets at different times:

```bash
# Morning questions
0 9 * * * cd /path && source .venv/bin/activate && python daily_runner.py --config config.morning.json

# Evening questions
0 18 * * * cd /path && source .venv/bin/activate && python daily_runner.py --config config.evening.json
```

### Disable URL Fetching

For faster responses (less accurate):

Edit [daily_runner.py:28-32](daily_runner.py:28-32):
```python
self.qa = QuestionAnswerer(
    groq_api_key=self.config.get("groq_api_key", ""),
    fetch_urls=False,  # Disable URL fetching
    max_urls=0
)
```

## Contributing

Feel free to open issues or submit pull requests on GitHub!

## License

MIT License - feel free to use this project however you like.
