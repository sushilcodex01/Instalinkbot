# 🤖 Advanced Media Bot - Instagram & YouTube Downloader

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/Telegram-Bot%20API-blue.svg" alt="Telegram Bot API">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/Status-Active-success.svg" alt="Status">
</p>

<p align="center">
  <strong>A sophisticated Telegram bot for seamless media downloading and sharing, specializing in Instagram and YouTube content retrieval with enhanced user interface and interaction capabilities.</strong>
</p>
## ✨ Replit link = https://replit.com/@yohidox425/TeleInstaBot
## ✨ Bot Demo = https://t.me/installinkbot

## 🌟 Features

### 📸 Instagram Integration
- **Profile Analytics** - Get comprehensive Instagram profile information
- **Story Downloads** - Download Instagram stories with ease
- **Posts & Reels** - Download photos, videos, and reels
- **Engagement Metrics** - View follower counts and profile statistics
- **Direct URL Support** - Process Instagram URLs directly

### 🎥 YouTube Integration  
- **HD Downloads** - Support for 144p to 1080p video quality
- **Audio Extraction** - High-quality MP3 audio extraction
- **Video Analytics** - Comprehensive video statistics and metadata
- **Multiple Format Support** - Various video and audio formats
- **Smart Detection** - Automatic URL detection for all YouTube formats

### 🚀 Advanced Features
- **Interactive UI** - Beautiful inline keyboards and menus
- **Batch Processing** - Handle multiple downloads simultaneously  
- **Quality Selection** - Choose from multiple quality options
- **Error Resilience** - Robust error handling and user feedback
- **Real-time Updates** - Live progress updates during downloads

## 🛠️ Technology Stack

- **Language**: Python 3.11+
- **Framework**: python-telegram-bot v22.3
- **Web Server**: Flask with webhook support
- **Media Processing**: yt-dlp for YouTube content
- **HTTP Client**: aiohttp and requests
- **Architecture**: Async/await with threaded execution

## 📦 Dependencies

```toml
aiohttp>=3.12.15
asyncio>=4.0.0  
flask>=3.1.1
python-telegram-bot>=22.3
requests>=2.32.4
yt-dlp>=2025.7.21
```

## 🚀 Quick Start

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/instagram-telegram-bot.git
cd instagram-telegram-bot
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
# or using pyproject.toml
pip install .
```

### 3. Set Environment Variables
```bash
export TELEGRAM_BOT_TOKEN="your_bot_token_here"
export WEBHOOK_URL="your_webhook_url" # Optional for webhook mode
export PORT=5000
```

### 4. Run the Bot
```bash
python main.py
```

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `TELEGRAM_BOT_TOKEN` | Your Telegram bot token from @BotFather | ✅ Yes | - |
| `WEBHOOK_URL` | Webhook URL for production deployment | ❌ No | - |
| `PORT` | Port for Flask web server | ❌ No | 5000 |

### Getting Bot Token
1. Message [@BotFather](https://t.me/botfather) on Telegram
2. Create a new bot with `/newbot`
3. Copy the bot token to your environment variables

## 🌐 Deployment Options

### 🔴 Render Deployment
```yaml
# render.yaml included
services:
  - type: web
    name: instagram-telegram-bot-python
    env: docker
    plan: free
```

### 🐳 Docker Deployment
```bash
docker build -t instagram-bot .
docker run -e TELEGRAM_BOT_TOKEN=your_token -p 5000:5000 instagram-bot
```

### 📱 Replit Deployment
1. Import this repository to Replit
2. Add `TELEGRAM_BOT_TOKEN` to secrets
3. Run the project

See detailed deployment guides:
- [Render Deployment Guide](RENDER_DEPLOYMENT.md)
- [Python Deployment Guide](PYTHON_DEPLOYMENT.md) 
- [Free Hosting Options](FREE_HOSTING_OPTIONS.md)

## 🎯 Usage

### Basic Commands
- `/start` - Welcome message and feature overview
- Send any Instagram or YouTube URL for instant processing
- Send Instagram username (e.g., `@cristiano`) for profile info

### Supported URL Formats

#### Instagram
- `https://www.instagram.com/p/[POST_ID]/`
- `https://instagram.com/stories/[USERNAME]/[STORY_ID]/`
- `https://www.instagram.com/reel/[REEL_ID]/`

#### YouTube  
- `https://www.youtube.com/watch?v=[VIDEO_ID]`
- `https://youtu.be/[VIDEO_ID]`
- `https://youtube.com/shorts/[VIDEO_ID]`

## 📊 Project Structure

```
├── main.py              # Main bot application
├── pyproject.toml       # Project dependencies  
├── requirements.txt     # Alternative dependency list
├── setup_webhook.py     # Webhook configuration
├── render.yaml          # Render deployment config
├── Dockerfile           # Docker deployment
├── replit.md           # Project documentation
└── README.md           # This file
```

## 🔧 Development

### Local Development
```bash
# Clone and install
git clone [repository]
cd instagram-telegram-bot
pip install -e .

# Set up environment
cp .env.example .env
# Edit .env with your bot token

# Run in development mode
python main.py
```

### Adding Features
1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 API Documentation

### Instagram API Endpoints
- Profile Info: `GET /instagram_info?username={username}`
- Download Content: `GET /download_instagram?url={instagram_url}`

### Response Format
```json
{
  "username": "example_user",
  "full_name": "Example User",
  "follower_count": 1000,
  "following_count": 500,
  "is_verified": false,
  "download_links": ["url1", "url2"]
}
```

## 🔒 Security & Privacy

- ✅ No user data is stored permanently
- ✅ All downloads are processed server-side
- ✅ Secure API communication with timeout handling
- ✅ Input validation and sanitization
- ⚠️ Uses external APIs for Instagram content access

## 🐛 Troubleshooting

### Common Issues

**Bot not responding**
- Verify `TELEGRAM_BOT_TOKEN` is correct
- Check webhook URL configuration
- Review server logs for errors

**Download failures**
- External API might be temporarily unavailable
- Check network connectivity
- Verify URL format is correct

**Quality issues**
- Try different quality settings
- Check if content is available in requested quality
- Some content may have download restrictions

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines:

1. **Fork** the repository
2. **Create** a feature branch
3. **Commit** your changes
4. **Push** to the branch  
5. **Open** a Pull Request

### Development Setup
```bash
# Install development dependencies
pip install -e .[dev]

# Run tests
python -m pytest

# Format code
black main.py
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot) - Telegram Bot API wrapper
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - YouTube downloading library
- [Flask](https://flask.palletsprojects.com/) - Web framework for webhooks

## 📞 Support

- 📧 **Issues**: [GitHub Issues](https://github.com/yourusername/instagram-telegram-bot/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/yourusername/instagram-telegram-bot/discussions)
- 📖 **Documentation**: See the `/docs` folder

---

<p align="center">
  <strong>⭐ Star this repository if you find it useful!</strong>
</p>

<p align="center">
  Made with ❤️ for the open-source community
</p>
