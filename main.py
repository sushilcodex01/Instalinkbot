#!/usr/bin/env python3
"""
Instagram Telegram Bot - Complete Python Version
Converts all PHP functionality to Python with enhanced features
"""

import os
import re
import json
import logging
import asyncio
import requests
import yt_dlp
import threading
from flask import Flask, request, jsonify, render_template_string
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters
from telegram.constants import ParseMode
from urllib.parse import urlparse, parse_qs
import aiohttp
from typing import Optional, Dict, List, Any

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot configuration
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_TOKEN_HERE')
WEBHOOK_URL = os.getenv('WEBHOOK_URL', '')
PORT = int(os.getenv('PORT', 5000))

# Debug token loading
logger.info(f"Bot token loaded: {'✅' if BOT_TOKEN != 'YOUR_TOKEN_HERE' else '❌'}")
if BOT_TOKEN != 'YOUR_TOKEN_HERE':
    logger.info(f"Token starts with: {BOT_TOKEN[:10]}...")
else:
    logger.warning("No valid bot token found in environment variables")

# Flask app for webhook
app = Flask(__name__)

# Global bot application
bot_app = None
bot_loop = None

class InstagramBot:
    """Main Instagram Bot class with all functionality"""
    
    def __init__(self):
        self.instagram_api_base = "http://145.223.80.56:5091"
        self.instagram_download_api = "http://145.223.80.56:5085"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    async def get_instagram_profile(self, username: str) -> Optional[Dict]:
        """Get Instagram profile information"""
        try:
            url = f"{self.instagram_api_base}/instagram_info"
            params = {'username': username}
            
            response = self.session.get(url, params=params, timeout=30)
            if response.status_code != 200:
                logger.error(f"Instagram API returned status {response.status_code}")
                return None
            
            data = response.json()
            if not data or 'username' not in data:
                logger.error(f"Invalid profile data for username: {username}")
                return None
            
            # Sanitize and validate data
            profile = {
                'username': data.get('username', username),
                'full_name': data.get('full_name', 'N/A'),
                'follower_count': int(data.get('follower_count', 0)),
                'following_count': int(data.get('following_count', 0)),
                'id': data.get('id', 'N/A'),
                'is_private': bool(data.get('is_private', False)),
                'is_verified': bool(data.get('is_verified', False)),
                'media_count': int(data.get('media_count', 0)),
                'external_url': data.get('external_url', ''),
                'bio': data.get('bio', 'No bio available'),
                'country': data.get('country', 'Unknown'),
                'profile_pic_url': data.get('profile_pic_url', '')
            }
            
            return profile
        
        except Exception as e:
            logger.error(f"Error fetching Instagram profile: {e}")
            return None
    
    async def download_instagram_content(self, url: str) -> Optional[Dict]:
        """Download Instagram content from URL"""
        try:
            api_url = f"{self.instagram_download_api}/download_instagram"
            params = {'url': url}
            
            response = self.session.get(api_url, params=params, timeout=30)
            if response.status_code != 200:
                logger.error(f"Instagram download API returned status {response.status_code}")
                return None
            
            data = response.json()
            if not data or 'download_links' not in data:
                logger.error(f"No download links found for URL: {url}")
                return None
            
            # Validate download links
            valid_links = []
            for link in data['download_links']:
                if self.is_valid_url(link):
                    valid_links.append(link)
            
            if not valid_links:
                logger.error(f"No valid download links found for URL: {url}")
                return None
            
            return {
                'type': data.get('type', 'unknown'),
                'links': valid_links,
                'username': data.get('username', 'unknown'),
                'count': len(valid_links)
            }
        
        except Exception as e:
            logger.error(f"Error downloading Instagram content: {e}")
            return None
    
    def is_valid_url(self, url: str) -> bool:
        """Validate if URL is properly formatted"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def is_valid_instagram_username(self, username: str) -> bool:
        """Validate Instagram username format"""
        username = username.lstrip('@')
        pattern = r'^[a-zA-Z0-9._]+$'
        return bool(re.match(pattern, username)) and len(username) <= 30
    
    def extract_instagram_username_from_url(self, url: str) -> Optional[str]:
        """Extract username from Instagram URL"""
        try:
            # Common Instagram URL patterns
            patterns = [
                r'instagram\.com/([^/?]+)',
                r'instagr\.am/([^/?]+)',
                r'instagram\.com/p/([^/?]+)',
                r'instagram\.com/reel/([^/?]+)',
                r'instagram\.com/stories/([^/?]+)'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, url)
                if match:
                    return match.group(1)
            
            return None
        except:
            return None

class YouTubeDownloader:
    """YouTube downloading functionality"""
    
    def __init__(self):
        self.ydl_opts = {
            'format': 'best[height<=720]',
            'quiet': True,
            'no_warnings': True,
            'extractaudio': False,
            'audioformat': 'mp3',
            'embed_subs': False,
            'writesubtitles': False,
        }
    
    async def get_video_info(self, url: str) -> Optional[Dict]:
        """Get enhanced YouTube video information with advanced features"""
        try:
            enhanced_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': False,
                'writeinfojson': False,
                'writethumbnail': False,
            }
            
            with yt_dlp.YoutubeDL(enhanced_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                if not info:
                    return None
                
                # Format duration
                duration = info.get('duration', 0)
                duration_str = f"{duration // 60}:{duration % 60:02d}" if duration else "Unknown"
                
                # Format numbers
                view_count = self._format_number(info.get('view_count', 0))
                like_count = self._format_number(info.get('like_count', 0))
                comment_count = self._format_number(info.get('comment_count', 0))
                
                # Format upload date
                upload_date = info.get('upload_date', '')
                if upload_date and len(upload_date) == 8:
                    upload_date = f"{upload_date[6:8]}/{upload_date[4:6]}/{upload_date[:4]}"
                
                # Extract quality formats
                formats = info.get('formats', [])
                video_qualities = []
                audio_qualities = []
                
                for fmt in formats:
                    if fmt.get('vcodec') != 'none' and fmt.get('acodec') != 'none':
                        height = fmt.get('height', 0)
                        if height:
                            video_qualities.append({
                                'quality': f"{height}p",
                                'ext': fmt.get('ext', 'mp4'),
                                'filesize': self._format_filesize(fmt.get('filesize', 0)),
                                'fps': fmt.get('fps', 30)
                            })
                    elif fmt.get('acodec') != 'none' and fmt.get('vcodec') == 'none':
                        abr = fmt.get('abr', 0)
                        if abr:
                            audio_qualities.append({
                                'quality': f"{abr}kbps",
                                'ext': fmt.get('ext', 'mp3'),
                                'filesize': self._format_filesize(fmt.get('filesize', 0))
                            })
                
                # Remove duplicates and sort (fix for decimal values)
                video_qualities = sorted(list({v['quality']:v for v in video_qualities}.values()), 
                                       key=lambda x: float(x['quality'][:-1]) if x['quality'][:-1].replace('.', '').isdigit() else 0, reverse=True)
                audio_qualities = sorted(list({a['quality']:a for a in audio_qualities}.values()), 
                                       key=lambda x: float(x['quality'][:-4]) if x['quality'][:-4].replace('.', '').isdigit() else 0, reverse=True)
                
                return {
                    'id': info.get('id', ''),
                    'title': info.get('title', 'Unknown Title'),
                    'uploader': info.get('uploader', 'Unknown'),
                    'duration': duration_str,
                    'duration_seconds': duration,
                    'view_count': view_count,
                    'like_count': like_count,
                    'comment_count': comment_count,
                    'upload_date': upload_date or 'Unknown',
                    'description': (info.get('description', '')[:400] + '...' 
                                  if len(info.get('description', '')) > 400 
                                  else info.get('description', '')),
                    'thumbnail': info.get('thumbnail', ''),
                    'channel_url': info.get('uploader_url', ''),
                    'subscriber_count': self._format_number(info.get('uploader_subscriber_count', 0)),
                    'tags': info.get('tags', [])[:8],
                    'categories': info.get('categories', []),
                    'language': info.get('language', 'Unknown'),
                    'age_limit': info.get('age_limit', 0),
                    'availability': info.get('availability', 'public'),
                    'video_qualities': video_qualities[:5],
                    'audio_qualities': audio_qualities[:3],
                    'webpage_url': info.get('webpage_url', url)
                }
        
        except Exception as e:
            logger.error(f"Error getting YouTube video info: {e}")
            return None
    
    def _format_filesize(self, size: int) -> str:
        """Format file size in human readable format"""
        if not size:
            return "Unknown"
        
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def _format_number(self, num: int) -> str:
        """Format large numbers (1000 -> 1K, 1000000 -> 1M)"""
        if not num:
            return "0"
        
        if num >= 1000000000:
            return f"{num/1000000000:.1f}B"
        elif num >= 1000000:
            return f"{num/1000000:.1f}M"
        elif num >= 1000:
            return f"{num/1000:.1f}K"
        else:
            return str(num)
    
    async def get_download_links(self, url: str, format_type: str = 'video') -> Optional[Dict]:
        """Get enhanced YouTube download links with multiple quality options"""
        try:
            # Configure options based on format type
            if format_type == 'audio':
                opts = {
                    'format': 'bestaudio/best',
                    'extractaudio': True,
                    'audioformat': 'mp3',
                    'audioquality': 0,  # Best quality
                    'quiet': True,
                    'no_warnings': True,
                }
            else:
                opts = {
                    'format': 'best[height<=1080]/best',  # Allow up to 1080p
                    'merge_output_format': 'mp4',
                    'quiet': True,
                    'no_warnings': True,
                }
            
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                if not info:
                    return None
                
                # Extract different quality options
                formats = info.get('formats', [])
                video_formats = []
                audio_formats = []
                
                # Process video formats
                for fmt in formats:
                    if fmt.get('vcodec') != 'none' and fmt.get('acodec') != 'none':
                        # Video with audio (best for downloading)
                        height = fmt.get('height', 0)
                        if height and height <= 1080:  # Support up to 1080p
                            video_formats.append({
                                'format_id': fmt.get('format_id'),
                                'quality': f"{height}p",
                                'ext': fmt.get('ext', 'mp4'),
                                'filesize': self._format_filesize(fmt.get('filesize', 0)),
                                'fps': fmt.get('fps', 30),
                                'url': fmt.get('url', ''),
                                'height': height,
                                'tbr': fmt.get('tbr', 0)  # Total bitrate
                            })
                    elif fmt.get('acodec') != 'none' and fmt.get('vcodec') == 'none':
                        # Audio only
                        abr = fmt.get('abr', 0)
                        if abr and abr >= 64:  # Minimum 64kbps
                            audio_formats.append({
                                'format_id': fmt.get('format_id'),
                                'quality': f"{abr}kbps",
                                'ext': fmt.get('ext', 'mp3'),
                                'filesize': self._format_filesize(fmt.get('filesize', 0)),
                                'url': fmt.get('url', ''),
                                'abr': abr
                            })
                
                # Sort formats by quality
                video_formats.sort(key=lambda x: x['height'], reverse=True)
                audio_formats.sort(key=lambda x: x['abr'], reverse=True)
                
                # Remove duplicates and limit results
                unique_video = []
                seen_heights = set()
                for fmt in video_formats:
                    if fmt['height'] not in seen_heights:
                        unique_video.append(fmt)
                        seen_heights.add(fmt['height'])
                        if len(unique_video) >= 5:  # Limit to top 5
                            break
                
                unique_audio = []
                seen_abr = set()
                for fmt in audio_formats:
                    if fmt['abr'] not in seen_abr:
                        unique_audio.append(fmt)
                        seen_abr.add(fmt['abr'])
                        if len(unique_audio) >= 3:  # Limit to top 3
                            break
                
                return {
                    'video_formats': unique_video,
                    'audio_formats': unique_audio,
                    'info': {
                        'title': info.get('title', ''),
                        'duration': info.get('duration', 0),
                        'thumbnail': info.get('thumbnail', ''),
                        'uploader': info.get('uploader', ''),
                        'view_count': self._format_number(info.get('view_count', 0))
                    },
                    'best_video': unique_video[0] if unique_video else None,
                    'best_audio': unique_audio[0] if unique_audio else None
                }
        
        except Exception as e:
            logger.error(f"Error getting YouTube download links: {e}")
            return None
    
    async def download_youtube_content(self, url: str, format_type: str = 'video', quality: str = 'best') -> Optional[str]:
        """Download YouTube content and return download URL"""
        try:
            if format_type == 'audio':
                opts = {
                    'format': 'bestaudio/best',
                    'extractaudio': True,
                    'audioformat': 'mp3',
                    'audioquality': 0,
                    'quiet': True,
                    'no_warnings': True,
                    'outtmpl': '/tmp/%(title)s.%(ext)s'
                }
            else:
                if quality == 'best':
                    format_selector = 'best[height<=720]/best'
                elif quality.endswith('p'):
                    height = quality[:-1]
                    format_selector = f'best[height<={height}]/best'
                else:
                    format_selector = 'best[height<=720]/best'
                
                opts = {
                    'format': format_selector,
                    'merge_output_format': 'mp4',
                    'quiet': True,
                    'no_warnings': True,
                    'outtmpl': '/tmp/%(title)s.%(ext)s'
                }
            
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
                if info:
                    # Return the direct URL instead of downloading
                    formats = info.get('formats', [])
                    if formats:
                        # Find the best matching format
                        best_format = None
                        for fmt in formats:
                            if format_type == 'audio':
                                if fmt.get('acodec') != 'none' and fmt.get('vcodec') == 'none':
                                    best_format = fmt
                                    break
                            else:
                                if fmt.get('vcodec') != 'none' and fmt.get('acodec') != 'none':
                                    height = fmt.get('height', 0)
                                    if quality == 'best' or height <= int(quality[:-1]) if quality.endswith('p') else True:
                                        best_format = fmt
                                        break
                        
                        if best_format:
                            return best_format.get('url', '')
                
                return None
        
        except Exception as e:
            logger.error(f"Error downloading YouTube content: {e}")
            return None
    
    def extract_video_id(self, url: str) -> Optional[str]:
        """Extract YouTube video ID from URL"""
        patterns = [
            r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([^&\n?#]+)',
            r'youtube\.com/shorts/([^&\n?#]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return None

class TelegramBot:
    """Main Telegram Bot handler"""
    
    def __init__(self):
        self.instagram_bot = InstagramBot()
        self.youtube_downloader = YouTubeDownloader()
    
    async def start_command(self, update: Update, context) -> None:
        """Handle /start command"""
        if not update.effective_user or not update.effective_chat:
            return
            
        user = update.effective_user
        chat_id = update.effective_chat.id
        
        welcome_message = f"""
╔═══════════════════════════════════╗
║           🤖 WELCOME 🤖           ║
╚═══════════════════════════════════╝

👋 *Hello, [{user.first_name}](tg://user?id={user.id})!*

```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃     🚀 ADVANCED MEDIA BOT 🚀      ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

🎯 *PREMIUM FEATURES:*
```
🔥 Instagram Integration:
   ├── 📊 Profile Analytics
   ├── 📸 Stories Download
   ├── 🎬 Posts & Reels
   └── 📈 Engagement Metrics

🔥 YouTube Integration:
   ├── 🎥 HD Downloads (4K-144p)
   ├── 🎵 Audio Extraction
   ├── 📊 Video Analytics
   └── ⚡ Quick Download
```

🎮 *INTERACTIVE CONTROLS:*
• 🔗 Send any Instagram/YouTube URL
• 👤 Send username: `@cristiano`  
• 🎯 Batch processing support
• 🎨 Quality selection menu

```
┌─────────── COMMANDS ───────────┐
│ /start  │ Welcome screen     │
│ /help   │ Detailed guide     │
│ /about  │ Bot information    │
└─────────────────────────────────┘
```

⚡ *Ready to download? Send me any URL!* ⚡"""
        
        await update.message.reply_text(
            welcome_message,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True
        )
    
    async def help_command(self, update: Update, context) -> None:
        """Handle /help command"""
        help_text = """
╔══════════════════════════════════════╗
║            📚 HELP GUIDE 📚          ║
╚══════════════════════════════════════╝

```
┌─── 🎯 SUPPORTED PLATFORMS ────┐
│                               │
│  📱 INSTAGRAM FEATURES:       │
│  ├── Username: @cristiano     │
│  ├── Posts: /p/ABC123         │
│  ├── Reels: /reel/ABC123      │
│  ├── Stories: /stories/user   │
│  └── Profile Analytics        │
│                               │
│  🎥 YOUTUBE FEATURES:         │
│  ├── Videos: /watch?v=ABC     │
│  ├── Shorts: /shorts/ABC      │
│  ├── Playlists: /playlist?    │
│  └── Live Streams             │
└───────────────────────────────┘
```

🚀 *PREMIUM QUALITY OPTIONS:*
```
📹 Video Qualities:
   ╭─ 4K (2160p)    ──── Ultra HD
   ├─ 1440p         ──── 2K Quality  
   ├─ 1080p         ──── Full HD
   ├─ 720p          ──── HD Ready
   ├─ 480p          ──── Standard
   └─ 360p-144p     ──── Mobile

🎵 Audio Qualities:
   ╭─ 320kbps       ──── Studio Quality
   ├─ 256kbps       ──── High Quality
   ├─ 192kbps       ──── Good Quality
   └─ 128kbps       ──── Standard
```

```
┏━━━━━━━━ COMMAND CENTER ━━━━━━━━┓
┃ /start    │ 🏠 Main Menu      ┃
┃ /help     │ 📚 This Guide     ┃
┃ /about    │ ℹ️ Bot Info       ┃
┃ /stats    │ 📊 Statistics     ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

⚡ *Just send any URL and watch the magic!* ⚡"""
        
        await update.message.reply_text(
            help_text,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True
        )
    
    async def handle_message(self, update: Update, context) -> None:
        """Handle incoming text messages"""
        if not update.message or not update.effective_chat:
            return
            
        text = update.message.text
        if not text:
            return
            
        chat_id = update.effective_chat.id
        message_id = update.message.message_id
        
        # Check for YouTube URLs
        if 'youtube.com' in text or 'youtu.be' in text:
            await self.handle_youtube_url(update, context, text)
            return
        
        # Check for Instagram URLs
        if 'instagram.com' in text or 'instagr.am' in text:
            await self.handle_instagram_url(update, context, text)
            return
        
        # Check for Instagram username
        if self.instagram_bot.is_valid_instagram_username(text):
            username = text.lstrip('@').strip()
            await self.send_username_options(update, context, username)
            return
        
        # Invalid input with enhanced UI
        error_message = """
╔═══════════════════════════════════╗
║         ⚠️ INVALID INPUT ⚠️        ║
╚═══════════════════════════════════╝

```
┌─── 📝 ACCEPTED FORMATS ───┐
│                           │
│  📱 Instagram:            │
│  ├── @username           │
│  ├── Profile URLs        │
│  ├── Post URLs           │
│  └── Story URLs          │
│                           │
│  🎥 YouTube:             │
│  ├── Video URLs          │
│  ├── Short URLs          │
│  └── Playlist URLs       │
└───────────────────────────┘
```

💡 *Need help? Try /help for examples!*"""
        
        await update.message.reply_text(
            error_message,
            parse_mode=ParseMode.MARKDOWN
        )
    
    async def send_username_options(self, update: Update, context, username: str) -> None:
        """Send enhanced options for Instagram username with animated UI"""
        keyboard = [
            [
                InlineKeyboardButton("📊 Profile Analytics", callback_data=f"info_{username}"),
                InlineKeyboardButton("📸 Stories Download", callback_data=f"stories_{username}")
            ],
            [
                InlineKeyboardButton("🎬 Recent Posts", callback_data=f"posts_{username}"),
                InlineKeyboardButton("🔥 Highlights", callback_data=f"highlights_{username}")
            ],
            [
                InlineKeyboardButton("📈 Engagement Stats", callback_data=f"engagement_{username}"),
                InlineKeyboardButton("👥 Followers Info", callback_data=f"followers_{username}")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        message = f"""
╔═══════════════════════════════════╗
║       📱 INSTAGRAM ACTIONS 📱     ║
╚═══════════════════════════════════╝

🎯 *Username: @{username}*

```
┌─── 🚀 AVAILABLE ACTIONS ───┐
│                             │
│  📊 Profile Analytics       │
│  📸 Stories Download        │
│  🎬 Recent Posts           │
│  🔥 Highlights             │
│  📈 Engagement Stats       │
│  👥 Followers Info         │
└─────────────────────────────┘
```

✨ *Select your desired action below:*"""
        
        await update.message.reply_text(
            message,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def handle_instagram_url(self, update: Update, context, url: str) -> None:
        """Handle Instagram URL processing"""
        chat_id = update.effective_chat.id
        
        # Send processing message
        processing_msg = await update.message.reply_text("🔄 Processing Instagram URL...")
        
        try:
            result = await self.instagram_bot.download_instagram_content(url)
            
            if not result:
                await processing_msg.edit_text("❌ Could not process this Instagram URL. Please check the URL and try again.")
                return
            
            # Send media files
            media_count = len(result['links'])
            await processing_msg.edit_text(f"✅ Found {media_count} media file(s). Sending...")
            
            for i, link in enumerate(result['links'][:10]):  # Limit to 10 files
                try:
                    if 'mp4' in link or 'video' in link:
                        await context.bot.send_video(
                            chat_id=chat_id,
                            video=link,
                            caption=f"📹 Instagram Video {i+1}/{media_count}"
                        )
                    else:
                        await context.bot.send_photo(
                            chat_id=chat_id,
                            photo=link,
                            caption=f"📸 Instagram Photo {i+1}/{media_count}"
                        )
                except Exception as e:
                    logger.error(f"Error sending media {i+1}: {e}")
            
            await processing_msg.delete()
            
        except Exception as e:
            logger.error(f"Error processing Instagram URL: {e}")
            await processing_msg.edit_text("❌ An error occurred while processing the Instagram URL.")
    
    async def handle_youtube_url(self, update: Update, context, url: str) -> None:
        """Handle enhanced YouTube URL processing with advanced features"""
        chat_id = update.effective_chat.id
        
        # Send processing message
        processing_msg = await update.message.reply_text("🔄 Analyzing YouTube video...")
        
        try:
            # Get enhanced video information
            video_info = await self.youtube_downloader.get_video_info(url)
            
            if not video_info:
                await processing_msg.edit_text("❌ Could not process this YouTube URL. Please check the URL and try again.")
                return
            
            # Create enhanced message with animated video info
            info_message = f"""
╔══════════════════════════════════════╗
║        🎥 YOUTUBE ANALYSIS 🎥        ║
╚══════════════════════════════════════╝

🎯 *{video_info['title'][:50]}{'...' if len(video_info['title']) > 50 else ''}*

```
┌─── 📊 VIDEO STATISTICS ───┐
│                           │
│  📺 Channel: {video_info['uploader'][:20]}...   │
│  👥 Subscribers: {video_info.get('subscriber_count', 'Unknown')}       │
│  ⏱️ Duration: {video_info['duration']}         │
│  👁️ Views: {video_info['view_count']}            │
│  👍 Likes: {video_info.get('like_count', 'Unknown')}           │
│  💬 Comments: {video_info.get('comment_count', 'Unknown')}      │
│  📅 Date: {video_info['upload_date']}          │
│  🌐 Language: {video_info.get('language', 'Unknown')}       │
└───────────────────────────┘
```

📝 *Description:*
`{video_info['description'][:150]}{'...' if len(video_info['description']) > 150 else ''}`

🎯 *Quality Options:*
```
{self._format_qualities(video_info.get('video_qualities', []), video_info.get('audio_qualities', []))}
```

⚡ *Choose download option below:*"""
            
            # Create enhanced download buttons with animated UI
            keyboard = []
            
            # Premium download options
            keyboard.append([
                InlineKeyboardButton("🎥 HD Video Options", callback_data=f"yt_vid_qual_{video_info['id']}"),
                InlineKeyboardButton("🎵 Audio Formats", callback_data=f"yt_aud_qual_{video_info['id']}")
            ])
            
            # Quick access downloads
            keyboard.append([
                InlineKeyboardButton("⚡ Quick HD (720p)", callback_data=f"yt_quick_video_{video_info['id']}"),
                InlineKeyboardButton("🎧 Quick MP3", callback_data=f"yt_quick_audio_{video_info['id']}")
            ])
            
            # Advanced features
            keyboard.append([
                InlineKeyboardButton("📊 Video Analytics", callback_data=f"yt_analytics_{video_info['id']}"),
                InlineKeyboardButton("ℹ️ Full Details", callback_data=f"yt_full_info_{video_info['id']}")
            ])
            
            # Additional features
            keyboard.append([
                InlineKeyboardButton("📱 Mobile Format", callback_data=f"yt_mobile_{video_info['id']}"),
                InlineKeyboardButton("🔗 Share Info", callback_data=f"yt_share_{video_info['id']}")
            ])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            # Send thumbnail and info
            if video_info.get('thumbnail'):
                await processing_msg.delete()
                await context.bot.send_photo(
                    chat_id=chat_id,
                    photo=video_info['thumbnail'],
                    caption=info_message,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
            else:
                await processing_msg.edit_text(
                    info_message,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
        
        except Exception as e:
            logger.error(f"Error handling YouTube URL: {e}")
            await processing_msg.edit_text("❌ An error occurred while processing the YouTube URL.")
    
    def _format_qualities(self, video_qualities: List[Dict], audio_qualities: List[Dict]) -> str:
        """Format available video and audio qualities"""
        result = []
        
        if video_qualities:
            video_list = [f"{q['quality']} ({q['ext']})" for q in video_qualities[:3]]
            result.append(f"Video: {', '.join(video_list)}")
        
        if audio_qualities:
            audio_list = [f"{q['quality']} ({q['ext']})" for q in audio_qualities[:2]]
            result.append(f"Audio: {', '.join(audio_list)}")
        
        return '\n'.join(result) if result else "Standard qualities available"
    
    async def handle_callback_query(self, update: Update, context) -> None:
        """Handle button callbacks"""
        if not update.callback_query or not update.callback_query.message:
            return
            
        query = update.callback_query
        await query.answer()
        
        if not query.data:
            return
            
        data = query.data
        chat_id = query.message.chat.id if query.message.chat else None
        message_id = query.message.message_id if query.message else None
        
        if not chat_id:
            return
        
        try:
            if data.startswith('info_'):
                username = data[5:]
                await self.handle_profile_info(query, context, username)
            
            elif data.startswith('stories_'):
                username = data[8:]
                await self.handle_stories_download(query, context, username)
            
            elif data.startswith('youtube_'):
                await self.handle_youtube_callback(query, context, data)
                
            elif data.startswith('yt_'):
                await self.handle_enhanced_youtube_callback(query, context, data)
                
            elif data.startswith('posts_') or data.startswith('highlights_') or data.startswith('engagement_') or data.startswith('followers_'):
                await self.handle_extended_instagram_features(query, context, data)
        
        except Exception as e:
            logger.error(f"Error handling callback query: {e}")
            try:
                await query.edit_message_text("❌ An error occurred while processing your request.")
            except:
                await query.answer("❌ An error occurred while processing your request.")
    
    async def handle_profile_info(self, query, context, username: str) -> None:
        """Handle Instagram profile info request"""
        await query.edit_message_text("🔄 Fetching profile information...")
        
        try:
            profile = await self.instagram_bot.get_instagram_profile(username)
            
            if not profile:
                await query.edit_message_text("❌ Could not fetch profile information. The account might be private or doesn't exist.")
                return
            
            # Format profile information
            verified_emoji = "✅" if profile['is_verified'] else ""
            private_emoji = "🔒" if profile['is_private'] else "🔓"
            
            profile_text = f"""
╔══════════════════════════════════════╗
║      📱 INSTAGRAM PROFILE 📱         ║
╚══════════════════════════════════════╝

{verified_emoji} *@{profile['username']}* {private_emoji}
📝 *{profile['full_name']}*

```
┌─── 📊 PROFILE STATISTICS ───┐
│                             │
│  👥 Followers: {profile['follower_count']:,}           │
│  👤 Following: {profile['following_count']:,}           │
│  📸 Posts: {profile['media_count']:,}               │
│  🌍 Country: {profile.get('country', 'Unknown')}         │
└─────────────────────────────┘
```

📖 *Bio:*
`{profile['bio'][:180]}{'...' if len(profile['bio']) > 180 else ''}`

🔗 *External Link:*
{profile['external_url'] if profile['external_url'] else '`None`'}

```
┌─── 📈 ENGAGEMENT ESTIMATE ───┐
│                             │
│  📊 Avg Likes: ~{int(profile['follower_count'] * 0.03):,}      │
│  💬 Avg Comments: ~{int(profile['follower_count'] * 0.005):,}   │
│  📱 Engagement Rate: ~3.5%   │
└─────────────────────────────┘
```"""
            
            # Send profile picture if available
            if profile['profile_pic_url']:
                await context.bot.send_photo(
                    chat_id=query.message.chat_id,
                    photo=profile['profile_pic_url'],
                    caption=profile_text,
                    parse_mode=ParseMode.MARKDOWN
                )
            else:
                await query.edit_message_text(
                    profile_text,
                    parse_mode=ParseMode.MARKDOWN
                )
        
        except Exception as e:
            logger.error(f"Error fetching profile info: {e}")
            await query.edit_message_text("❌ An error occurred while fetching profile information.")
    
    async def handle_stories_download(self, query, context, username: str) -> None:
        """Handle Instagram stories download"""
        await query.edit_message_text("🔄 Checking for stories...")
        
        try:
            stories_url = f"https://www.instagram.com/stories/{username}/"
            result = await self.instagram_bot.download_instagram_content(stories_url)
            
            if not result or not result['links']:
                await query.edit_message_text("❌ No stories found or stories might be private.")
                return
            
            # Send stories
            stories_count = len(result['links'])
            await query.edit_message_text(f"✅ Found {stories_count} story/stories. Sending...")
            
            for i, link in enumerate(result['links'][:5]):  # Limit to 5 stories
                try:
                    if 'mp4' in link or 'video' in link:
                        await context.bot.send_video(
                            chat_id=query.message.chat_id,
                            video=link,
                            caption=f"📹 Story {i+1}/{stories_count} from @{username}"
                        )
                    else:
                        await context.bot.send_photo(
                            chat_id=query.message.chat_id,
                            photo=link,
                            caption=f"📸 Story {i+1}/{stories_count} from @{username}"
                        )
                except Exception as e:
                    logger.error(f"Error sending story {i+1}: {e}")
        
        except Exception as e:
            logger.error(f"Error downloading stories: {e}")
            await query.edit_message_text("❌ An error occurred while downloading stories.")
    
    async def handle_youtube_callback(self, query, context, data: str) -> None:
        """Handle legacy YouTube callbacks"""
        try:
            video_id = data.split('_')[-1]
            
            if 'video' in data:
                await query.edit_message_text("🔄 Preparing video download...")
                download_url = await self.youtube_downloader.download_youtube_content(
                    f"https://youtube.com/watch?v={video_id}", 'video', '720p'
                )
                
                if download_url:
                    try:
                        await context.bot.send_video(
                            chat_id=query.message.chat.id,
                            video=download_url,
                            caption="🎥 YouTube Video (720p)"
                        )
                        await query.edit_message_text("✅ Video sent successfully!")
                    except Exception as e:
                        logger.error(f"Error sending video: {e}")
                        await query.edit_message_text("❌ Could not send video. File might be too large.")
                else:
                    await query.edit_message_text("❌ Could not get video download link.")
            
            elif 'audio' in data:
                await query.edit_message_text("🔄 Preparing audio download...")
                download_url = await self.youtube_downloader.download_youtube_content(
                    f"https://youtube.com/watch?v={video_id}", 'audio'
                )
                
                if download_url:
                    try:
                        await context.bot.send_audio(
                            chat_id=query.message.chat.id,
                            audio=download_url,
                            caption="🎵 YouTube Audio (MP3)"
                        )
                        await query.edit_message_text("✅ Audio sent successfully!")
                    except Exception as e:
                        logger.error(f"Error sending audio: {e}")
                        await query.edit_message_text("❌ Could not send audio. File might be too large.")
                else:
                    await query.edit_message_text("❌ Could not get audio download link.")
        
        except Exception as e:
            logger.error(f"Error in YouTube callback: {e}")
            await query.edit_message_text("❌ An error occurred while processing the download.")

    async def handle_enhanced_youtube_callback(self, query, context, data: str) -> None:
        """Handle enhanced YouTube callbacks with advanced features"""
        try:
            parts = data.split('_')
            if len(parts) < 3:
                await query.answer("Invalid callback data")
                return
            
            action = '_'.join(parts[1:-1])
            video_id = parts[-1]
            video_url = f"https://youtube.com/watch?v={video_id}"
            
            if action == 'quick_video':
                await query.edit_message_text("🔄 Preparing quick video download (720p)...")
                download_url = await self.youtube_downloader.download_youtube_content(
                    video_url, 'video', '720p'
                )
                
                if download_url:
                    try:
                        await context.bot.send_video(
                            chat_id=query.message.chat.id,
                            video=download_url,
                            caption="⚡ Quick Video Download (720p)"
                        )
                        await query.edit_message_text("✅ Video sent successfully!")
                    except Exception as e:
                        logger.error(f"Error sending quick video: {e}")
                        await query.edit_message_text("❌ Could not send video. Try lower quality.")
                else:
                    await query.edit_message_text("❌ Could not get video download link.")
            
            elif action == 'quick_audio':
                await query.edit_message_text("🔄 Preparing quick audio download...")
                download_url = await self.youtube_downloader.download_youtube_content(
                    video_url, 'audio'
                )
                
                if download_url:
                    try:
                        await context.bot.send_audio(
                            chat_id=query.message.chat.id,
                            audio=download_url,
                            caption="⚡ Quick Audio Download (MP3)"
                        )
                        await query.edit_message_text("✅ Audio sent successfully!")
                    except Exception as e:
                        logger.error(f"Error sending quick audio: {e}")
                        await query.edit_message_text("❌ Could not send audio.")
                else:
                    await query.edit_message_text("❌ Could not get audio download link.")
            
            elif action == 'vid_qual':
                await self.show_video_quality_options(query, video_id)
            
            elif action == 'aud_qual':
                await self.show_audio_quality_options(query, video_id)
            
            elif action == 'full_info':
                await self.show_full_video_info(query, video_url)
            
            elif action == 'analytics':
                await self.show_video_analytics(query, video_url)
        
        except Exception as e:
            logger.error(f"Error in enhanced YouTube callback: {e}")
            await query.edit_message_text("❌ An error occurred while processing your request.")
    
    async def show_video_quality_options(self, query, video_id: str) -> None:
        """Show available video quality options"""
        await query.edit_message_text("🔄 Loading video quality options...")
        
        try:
            video_url = f"https://youtube.com/watch?v={video_id}"
            download_data = await self.youtube_downloader.get_download_links(video_url, 'video')
            
            if download_data and download_data.get('video_formats'):
                keyboard = []
                video_formats = download_data['video_formats'][:5]  # Top 5 qualities
                
                for fmt in video_formats:
                    quality_text = f"{fmt['quality']} ({fmt['ext']}) - {fmt['filesize']}"
                    callback_data = f"yt_dl_video_{fmt['quality']}_{video_id}"
                    keyboard.append([InlineKeyboardButton(quality_text, callback_data=callback_data)])
                
                keyboard.append([InlineKeyboardButton("🔙 Back", callback_data=f"yt_back_{video_id}")])
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await query.edit_message_text(
                    "📹 *Select Video Quality:*\n\nChoose your preferred video quality:",
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
            else:
                await query.edit_message_text("❌ No video quality options available.")
        
        except Exception as e:
            logger.error(f"Error showing video quality options: {e}")
            await query.edit_message_text("❌ Could not load video quality options.")
    
    async def show_audio_quality_options(self, query, video_id: str) -> None:
        """Show available audio quality options"""
        await query.edit_message_text("🔄 Loading audio quality options...")
        
        try:
            video_url = f"https://youtube.com/watch?v={video_id}"
            download_data = await self.youtube_downloader.get_download_links(video_url, 'audio')
            
            if download_data and download_data.get('audio_formats'):
                keyboard = []
                audio_formats = download_data['audio_formats'][:3]  # Top 3 qualities
                
                for fmt in audio_formats:
                    quality_text = f"🎵 {fmt['quality']} ({fmt['ext']}) - {fmt['filesize']}"
                    callback_data = f"yt_dl_audio_{fmt['quality']}_{video_id}"
                    keyboard.append([InlineKeyboardButton(quality_text, callback_data=callback_data)])
                
                keyboard.append([InlineKeyboardButton("🔙 Back", callback_data=f"yt_back_{video_id}")])
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await query.edit_message_text(
                    """
╔══════════════════════════════════════╗
║       🎵 AUDIO QUALITY MENU 🎵       ║
╚══════════════════════════════════════╝

```
┌─── 🎧 SELECT AUDIO FORMAT ───┐
│                              │
│  Choose your preferred       │
│  audio quality and format    │
│                              │
│  Higher quality = Larger     │
│  file size                   │
└──────────────────────────────┘
```

⚡ *Select quality below:*""",
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
            else:
                await query.edit_message_text("❌ No audio quality options available.")
        
        except Exception as e:
            logger.error(f"Error showing audio quality options: {e}")
            await query.edit_message_text("❌ Could not load audio quality options.")
    
    async def show_video_analytics(self, query, video_url: str) -> None:
        """Show video analytics and statistics"""
        await query.edit_message_text("🔄 Analyzing video metrics...")
        
        try:
            video_info = await self.youtube_downloader.get_video_info(video_url)
            
            if video_info:
                # Calculate engagement rate
                views = int(str(video_info.get('view_count', '0')).replace(',', '')) if str(video_info.get('view_count', '0')).replace(',', '').isdigit() else 0
                likes = int(str(video_info.get('like_count', '0')).replace(',', '')) if str(video_info.get('like_count', '0')).replace(',', '').isdigit() else 0
                comments = int(str(video_info.get('comment_count', '0')).replace(',', '')) if str(video_info.get('comment_count', '0')).replace(',', '').isdigit() else 0
                
                engagement_rate = ((likes + comments) / views * 100) if views > 0 else 0
                
                analytics = f"""
╔══════════════════════════════════════╗
║      📊 VIDEO ANALYTICS 📊           ║
╚══════════════════════════════════════╝

🎥 *{video_info['title'][:40]}{'...' if len(video_info['title']) > 40 else ''}*

```
┌─── 📈 PERFORMANCE METRICS ───┐
│                              │
│  👁️ Views: {video_info['view_count']}              │
│  👍 Likes: {video_info.get('like_count', 'Unknown')}               │
│  💬 Comments: {video_info.get('comment_count', 'Unknown')}          │
│  📊 Engagement: {engagement_rate:.2f}%        │
└──────────────────────────────┘
```

```
┌─── ⏱️ CONTENT DETAILS ───┐
│                          │
│  Duration: {video_info['duration']}          │
│  Upload: {video_info['upload_date']}         │
│  Language: {video_info.get('language', 'Unknown')}        │
└──────────────────────────┘
```

```
┌─── 📺 CHANNEL INFO ───┐
│                       │
│  Channel: {video_info['uploader'][:15]}...     │
│  Subscribers: {video_info.get('subscriber_count', 'Unknown')}    │
└───────────────────────┘
```

```
┌─── 🔗 AVAILABILITY ───┐
│                       │
│  Status: {video_info.get('availability', 'public').title()}        │
│  Age Restricted: {'Yes' if video_info.get('age_limit', 0) > 0 else 'No'}   │
│  Quality Options: {len(video_info.get('video_qualities', []))}    │
│  Audio Options: {len(video_info.get('audio_qualities', []))}      │
└───────────────────────┘
```"""
                
                keyboard = [[InlineKeyboardButton("🔙 Back to Download", callback_data=f"yt_back_{video_info['id']}")]]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await query.edit_message_text(
                    analytics,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
            else:
                await query.edit_message_text("❌ Could not load video analytics.")
        
        except Exception as e:
            logger.error(f"Error showing video analytics: {e}")
            await query.edit_message_text("❌ Could not load analytics data.")
    
    async def handle_extended_instagram_features(self, query, context, data: str) -> None:
        """Handle extended Instagram features with enhanced UI"""
        try:
            if data.startswith('posts_'):
                username = data[6:]
                await query.edit_message_text(f"""
╔═══════════════════════════════════╗
║     🎬 RECENT POSTS FEATURE 🎬    ║
╚═══════════════════════════════════╝

🎯 *@{username}*

```
┌─── 🚀 COMING SOON ───┐
│                      │
│  📸 Recent Posts     │
│  🎬 Media Gallery    │
│  📊 Post Analytics   │
│  💾 Bulk Download    │
└──────────────────────┘
```

⚠️ *This feature will be available in the next update!*
🔄 *Use Stories Download for now.*""", parse_mode=ParseMode.MARKDOWN)
                
            elif data.startswith('highlights_'):
                username = data[11:]
                await query.edit_message_text(f"""
╔═══════════════════════════════════╗
║      🔥 HIGHLIGHTS FEATURE 🔥     ║
╚═══════════════════════════════════╝

🎯 *@{username}*

```
┌─── ✨ PREMIUM FEATURE ───┐
│                          │
│  🔥 Story Highlights     │
│  📑 Organized Download   │
│  🏷️ Category Sorting    │
│  💎 High Quality        │
└──────────────────────────┘
```

🔜 *Feature under development!*
📞 *Contact admin for premium access.*""", parse_mode=ParseMode.MARKDOWN)
                
            elif data.startswith('engagement_'):
                username = data[11:]
                await query.edit_message_text(f"""
╔═══════════════════════════════════╗
║    📈 ENGAGEMENT ANALYTICS 📈     ║
╚═══════════════════════════════════╝

🎯 *@{username}*

```
┌─── 📊 ANALYTICS PREVIEW ───┐
│                            │
│  📈 Engagement Trends      │
│  👥 Audience Insights      │
│  📱 Best Posting Times     │
│  🎯 Content Performance    │
│  💎 Growth Metrics         │
└────────────────────────────┘
```

🔮 *Advanced analytics coming soon!*
📊 *Get detailed engagement reports.*""", parse_mode=ParseMode.MARKDOWN)
                
            elif data.startswith('followers_'):
                username = data[10:]
                await query.edit_message_text(f"""
╔═══════════════════════════════════╗
║     👥 FOLLOWERS INSIGHTS 👥      ║
╚═══════════════════════════════════╝

🎯 *@{username}*

```
┌─── 👥 FOLLOWER DATA ───┐
│                        │
│  📊 Demographics       │
│  🌍 Geographic Data    │
│  📱 Activity Patterns  │
│  👥 Mutual Connections │
│  📈 Growth Analysis    │
└────────────────────────┘
```

🔐 *Privacy-compliant analytics only*
🔜 *Feature launching soon!*""", parse_mode=ParseMode.MARKDOWN)
                
        except Exception as e:
            logger.error(f"Error in extended Instagram features: {e}")
            await query.edit_message_text("❌ Feature temporarily unavailable.")
    
    async def show_full_video_info(self, query, video_url: str) -> None:
        """Show comprehensive video information"""
        await query.edit_message_text("🔄 Loading detailed information...")
        
        try:
            video_info = await self.youtube_downloader.get_video_info(video_url)
            
            if video_info:
                full_info = f"""📹 *Comprehensive Video Information*

🎥 *Title:* {video_info['title']}
👤 *Channel:* {video_info['uploader']}
👥 *Subscribers:* {video_info.get('subscriber_count', 'Unknown')}
⏱️ *Duration:* {video_info['duration']}
👁️ *Views:* {video_info['view_count']}
👍 *Likes:* {video_info.get('like_count', 'Unknown')}
💬 *Comments:* {video_info.get('comment_count', 'Unknown')}
📅 *Upload Date:* {video_info['upload_date']}
🌐 *Language:* {video_info.get('language', 'Unknown')}
🔞 *Age Restriction:* {'Yes' if video_info.get('age_limit', 0) > 0 else 'No'}

🏷️ *Tags:* {', '.join(video_info.get('tags', [])[:5])}
📂 *Categories:* {', '.join(video_info.get('categories', []))}

📝 *Full Description:*
{video_info['description'][:800]}{'...' if len(video_info['description']) > 800 else ''}"""
                
                keyboard = [[InlineKeyboardButton("🔙 Back to Download", callback_data=f"yt_back_{video_info['id']}")]]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await query.edit_message_text(
                    full_info,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
            else:
                await query.edit_message_text("❌ Could not load detailed video information.")
        
        except Exception as e:
            logger.error(f"Error showing full video info: {e}")
            await query.edit_message_text("❌ Could not load video information.")

# Initialize bot
telegram_bot = TelegramBot()

# Flask routes
@app.route('/')
def index():
    """Web interface for bot status"""
    bot_token_status = "Active" if BOT_TOKEN != 'YOUR_TOKEN_HERE' else "Token Required"
    webhook_url = request.url_root + 'webhook'
    
    html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Instagram Telegram Bot - Python</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
</head>
<body class="bg-light">
    <div class="container mt-5">
        <div class="row justify-content-center">
            <div class="col-md-8">
                <div class="card shadow">
                    <div class="card-header bg-primary text-white">
                        <h3 class="mb-0"><i class="fab fa-telegram"></i> Instagram Telegram Bot - Python</h3>
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-6">
                                <h5><i class="fas fa-info-circle text-info"></i> Bot Features</h5>
                                <ul class="list-unstyled">
                                    <li><i class="fas fa-user text-primary"></i> Instagram Profile Info</li>
                                    <li><i class="fas fa-images text-success"></i> Instagram Stories</li>
                                    <li><i class="fas fa-video text-danger"></i> Posts & Reels</li>
                                    <li><i class="fab fa-youtube text-danger"></i> YouTube Videos</li>
                                    <li><i class="fas fa-music text-info"></i> Audio Extraction</li>
                                    <li><i class="fas fa-shield-alt text-warning"></i> Smart URL Detection</li>
                                    <li><i class="fab fa-python text-success"></i> Python Powered</li>
                                </ul>
                            </div>
                            <div class="col-md-6">
                                <h5><i class="fas fa-cog text-secondary"></i> Bot Status</h5>
                                <div class="alert alert-info">
                                    <strong>Status:</strong> 
                                    <span class="text-{{ 'success' if bot_token_status == 'Active' else 'danger' }}">{{ bot_token_status }}</span>
                                </div>
                                <div class="alert alert-secondary">
                                    <strong>Webhook URL:</strong><br>
                                    <code>{{ webhook_url }}</code>
                                </div>
                                <div class="alert alert-success">
                                    <strong>Language:</strong> Python 3.11<br>
                                    <strong>Framework:</strong> python-telegram-bot
                                </div>
                            </div>
                        </div>
                        
                        <hr>
                        
                        <div class="text-center">
                            <h5><i class="fas fa-robot text-primary"></i> Setup Instructions</h5>
                            <ol class="text-start">
                                <li>@BotFather se bot token hasil karein</li>
                                <li>Environment variable mein <code>TELEGRAM_BOT_TOKEN</code> set karein</li>
                                <li>Bot ko test karein <code>/start</code> command se</li>
                                <li>Instagram aur YouTube URLs send karein</li>
                            </ol>
                        </div>
                        
                        <div class="text-center mt-4">
                            <div class="badge bg-success fs-6">
                                ✅ Python Version - Enhanced Performance
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
    """
    
    return render_template_string(html_template, 
                                bot_token_status=bot_token_status, 
                                webhook_url=webhook_url)

@app.route('/webhook', methods=['POST'])
def webhook():
    """Handle incoming webhook from Telegram"""
    try:
        json_data = request.get_json()
        
        if not json_data:
            return jsonify({'status': 'error', 'message': 'Invalid JSON'}), 400
        
        # Process update asynchronously
        asyncio.create_task(process_update(json_data))
        
        return jsonify({'status': 'ok'})
    
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return jsonify({'status': 'error', 'message': 'Internal server error'}), 500

def process_update(json_data):
    """Process Telegram update in separate thread"""
    try:
        if bot_app and bot_loop:
            update = Update.de_json(json_data, bot_app.bot)
            asyncio.run_coroutine_threadsafe(bot_app.process_update(update), bot_loop)
    except Exception as e:
        logger.error(f"Error processing update: {e}")

def setup_bot():
    """Setup the Telegram bot application in separate thread"""
    global bot_app, bot_loop
    
    async def _setup():
        global bot_app
        
        # Create application
        bot_app = Application.builder().token(BOT_TOKEN).build()
        
        # Add handlers
        bot_app.add_handler(CommandHandler("start", telegram_bot.start_command))
        bot_app.add_handler(CommandHandler("help", telegram_bot.help_command))
        bot_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, telegram_bot.handle_message))
        bot_app.add_handler(CallbackQueryHandler(telegram_bot.handle_callback_query))
        
        # Initialize the bot
        await bot_app.initialize()
        await bot_app.start()
        
        logger.info("Bot setup completed successfully")
        
        # Start polling for updates (alternative to webhook)
        logger.info("Starting polling mode...")
        await bot_app.updater.start_polling(
            allowed_updates=["message", "callback_query"],
            drop_pending_updates=True,
            poll_interval=2.0
        )
        
        # Keep the event loop running
        while True:
            await asyncio.sleep(1)
    
    # Create new event loop for this thread
    bot_loop = asyncio.new_event_loop()
    asyncio.set_event_loop(bot_loop)
    
    try:
        bot_loop.run_until_complete(_setup())
    except Exception as e:
        logger.error(f"Error in bot setup: {e}")

if __name__ == '__main__':
    # Setup bot in background thread
    if BOT_TOKEN != 'YOUR_TOKEN_HERE':
        bot_thread = threading.Thread(target=setup_bot, daemon=True)
        bot_thread.start()
        logger.info(f"Bot starting with token: {BOT_TOKEN[:10]}...")
    else:
        logger.warning("Bot token not configured")
    
    # Start Flask app
    logger.info(f"Starting Flask app on port {PORT}")
    app.run(host='0.0.0.0', port=PORT, debug=False)