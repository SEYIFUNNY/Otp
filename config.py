# config.py

# =========================================================
# Telegram Bot & Channel Settings
# =========================================================

# Your Telegram bot token from @BotFather
BOT_TOKEN = "PASTE_YOUR_BOT_TOKEN_HERE"

# Your Telegram User ID. Only this user can control the bot.
# Get it from @userinfobot
ADMIN_ID = 123456789  # Example: 123456789

# The Telegram Group/Channel ID where OTPs will be forwarded.
# NOTE: The bot must be an admin in this group/channel.
# Get it from @userinfobot (for groups) or manually (for channels)
# Use a negative sign for group IDs, e.g., -1234567890123
GROUP_ID = -1234567890123  # Example: -1234567890123

# The link to your Telegram channel. This will be used in the "Channel" button.
CHANNEL_LINK = "https://t.me/oxfreeid"  # Replace with your actual channel link

# =========================================================
# IVASMS.com Settings
# =========================================================

# Your login credentials for IVASMS.com
LOGIN_EMAIL = "your_email@example.com"
LOGIN_PASSWORD = "your_password"

# Main URLs for the IVASMS platform
LOGIN_URL = "https://ivasms.com/login"
GET_SMS_URL = "https://www.ivasms.com/portal/sms/received/getsms"
GET_NUMBER_URL = "https://www.ivasms.com/portal/sms/received/getsms/number"
GET_OTP_URL = "https://www.ivasms.com/portal/sms/received/getsms/number/sms"
DASHBOARD_URL = "https://www.ivasms.com/portal" # Added for panel monitoring

# =========================================================
# Worker & Other Configurations
# =========================================================

# Time interval in seconds between each fetch cycle.
# Set to a higher value to reduce server load.
FETCH_INTERVAL = 30  # Fetch every 30 seconds

# Headers to be used for requests to the IVASMS platform.
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Content-Type': 'application/x-www-form-urlencoded',
    'Origin': 'https://ivasms.com',
    'Connection': 'keep-alive'
}

# The number of characters to display at the beginning and end of the phone number.
# The middle will be masked with asterisks.
MASK_PREFIX_LEN = 4
MASK_SUFFIX_LEN = 2

# Global variable to store the CSRF token after a successful login.
CSRF_TOKEN = ""

# A dictionary to map keywords in the SMS message to service names.
# The bot will attempt to detect the service based on these keywords.
SERVICES = {
    'whatsapp': '🟢 WhatsApp',
    'amazon': '🛒 Amazon',
    'microsoft': '🟦 Microsoft',
    'telegram': '✈️ Telegram',
    'snapchat': '👻 Snapchat',
    'tinder': '🔥 Tinder',
    'google': '🌐 Google',
    'binance': '💰 Binance',
    'facebook': '👍 Facebook'
}

# A dictionary to map country codes to their flag emojis and names.
# This helps in providing country context for each OTP message.
COUNTRY_FLAGS = {
    '234': '🇳🇬 Nigeria',
    '51': '🇵🇪 Peru',
    '880': '🇧🇩 Bangladesh',
    '62': '🇮🇩 Indonesia',
    '91': '🇮🇳 India',
    '63': '🇵🇭 Philippines',
    '84': '🇻🇳 Vietnam',
    '1': '🇺🇸 USA',
    '44': '🇬🇧 UK'
}

# A dictionary to map country prefixes to full country names.
COUNTRY_NAMES = {
    'NIGERIA': 'Nigeria',
    'PERU': 'Peru',
    'BANGLADESH': 'Bangladesh',
    'INDONESIA': 'Indonesia',
    'INDIA': 'India',
    'PHILIPPINES': 'Philippines',
    'VIETNAM': 'Vietnam',
    'IVORY COAST': 'Ivory Coast',
    'SENEGAL': 'Senegal',
    'KENYA': 'Kenya',
    'SLOVENIA': 'Slovenia',
    'TUNISIA': 'Tunisia',
    'ALGERIA': 'Algeria',
    'CENTRAL AFRICAN REPUBLIC': 'Central African Republic'
}

# A dictionary to suggest VPN and server for specific countries.
VPN_SUGGESTIONS = {
    "Nigeria": "Proton VPN - Nigeria server",
    "Peru": "NordVPN - Peru server",
    "Bangladesh": "Surfshark - Bangladesh server",
    "Indonesia": "ExpressVPN - Indonesia server",
    "India": "Proton VPN - India server",
    "Philippines": "CyberGhost - Philippines server",
    "Vietnam": "NordVPN - Vietnam server",
    "Ivory Coast": "ExpressVPN - Ivory Coast server",
    "Senegal": "Surfshark - Senegal server",
    "Kenya": "Proton VPN - Kenya server",
    "Slovenia": "NordVPN - Slovenia server",
    "Tunisia": "CyberGhost - Tunisia server",
    "Algeria": "ExpressVPN - Algeria server",
    "Central African Republic": "Surfshark - Central African Republic server"
}


