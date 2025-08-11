0xTeamOTPs: Automated OTP Scraper and Forwarder
0xTeamOTPs is a Python bot designed to automatically log in to the ivasms.com platform, scrape for new incoming OTPs, and forward them to a designated Telegram group. It's a powerful tool for monitoring and receiving OTP messages for various services.
Features
Automatic Login: Logs into ivasms.com using provided credentials to maintain an active session.
OTP Scraping: Continuously monitors the platform for new SMS messages and extracts OTPs.
Telegram Integration: Forwards detected OTPs to a Telegram group in a clear, formatted message.
Rich Message Formatting: Each forwarded message includes key details like the time the OTP was received, country, service (e.g., WhatsApp, Snapchat), and the full message content.
Error Handling: Automatically attempts to re-login if the session expires and logs any errors encountered.
Admin Commands: The bot can be controlled using a set of commands via Telegram, allowing you to start/stop the worker, check status, clear the database, or view logs.
Installation
Clone the repository:
git clone https://github.com/your-username/0xTeamOTPs.git
cd 0xTeamOTPs 


Install dependencies:
pip install -r requirements.txt


Configure the bot:
Rename config.py.example to config.py.
Edit config.py with your Telegram bot token, ivasms.com login details, and other settings.
<!-- end list --># config.py

# Telegram Bot settings
BOT_TOKEN = "PASTE_YOUR_BOT_TOKEN_HERE"
ADMIN_ID = 123456789  # Your Telegram User ID
GROUP_ID = -1234567890 # Your Telegram Group ID
CHANNEL_LINK = "https://t.me/yourchannel"

# IVASMS Login Credentials
LOGIN_EMAIL = "PASTE_YOUR_EMAIL_HERE"
LOGIN_PASSWORD = "PASTE_YOUR_PASSWORD_HERE"

# ... other configurations


Run the bot:
python3 main.py


Usage
Once the bot is running, you can interact with it on Telegram using the following commands:
/start: Shows the bot's status and control buttons.
/on: Starts the OTP scraping worker.
/off: Stops the OTP scraping worker.
/status: Checks the current status of the worker and the number of stored OTPs.
/clear: Deletes all stored OTPs from the database.
/errors: Displays the most recent error logs.
Requirements
Python 3.8+
aiogram
requests
beautifulsoup4
asyncio
License
This project is licensed under the MIT License.
