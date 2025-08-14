# Installation Guide - Instagram & YouTube Telegram Bot

## Dependencies List

### Current Dependencies (from pyproject.toml)
```
aiohttp>=3.12.15
asyncio>=4.0.0
flask>=3.1.1
python-telegram-bot>=22.3
requests>=2.32.4
yt-dlp>=2025.7.21
```

## Installation Methods

### 1. For Replit (Current Environment)
Dependencies are automatically managed via `pyproject.toml`. No manual installation needed.

### 2. For Local Development
Create a `requirements.txt` file with:
```
python-telegram-bot==22.3
aiohttp==3.9.5
requests==2.31.0
yt-dlp==2024.8.6
flask==3.0.3
```

Then install:
```bash
pip install -r requirements.txt
```

### 3. Manual Installation
```bash
pip install python-telegram-bot aiohttp requests yt-dlp flask
```

## Environment Setup

### Required Environment Variables
```
TELEGRAM_BOT_TOKEN=your_bot_token_here
```

### Optional Settings
```
PORT=5000
DEBUG=False
```

## Running the Bot

### Development Mode
```bash
python main.py
```

### Production Mode
```bash
python main.py --production
```

## Features Included
- Instagram profile information retrieval
- Instagram stories, posts, reels download
- YouTube video download with quality selection
- YouTube audio extraction (MP3)
- Interactive UI with animations
- Error handling and user feedback
- Webhook and polling support

## Project Structure
```
├── main.py              # Main bot application
├── pyproject.toml       # Replit dependencies
├── dependencies.txt     # Alternative dependencies list
├── setup_webhook.py     # Webhook configuration
├── render.yaml          # Render deployment config
├── Dockerfile           # Docker deployment
├── replit.md           # Project documentation
└── README files        # Setup guides
```

## Deployment Options
1. **Replit** - Current environment (recommended)
2. **Render.com** - Free hosting option
3. **Docker** - Containerized deployment
4. **VPS** - Virtual private server

See deployment guides in the respective README files.