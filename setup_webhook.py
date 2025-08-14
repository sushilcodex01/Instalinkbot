#!/usr/bin/env python3
"""
Telegram Bot Webhook Setup Script
"""

import os
import requests

BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
REPL_SLUG = os.getenv('REPL_SLUG', 'unnamed-repl')
REPL_OWNER = os.getenv('REPL_OWNER', 'user')

def setup_webhook():
    """Setup Telegram webhook for the bot"""
    if not BOT_TOKEN or BOT_TOKEN == 'YOUR_TOKEN_HERE':
        print("❌ Bot token not configured")
        return False
    
    # Construct webhook URL
    webhook_url = f"https://{REPL_SLUG}.{REPL_OWNER}.repl.co/webhook"
    
    # Setup webhook
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook"
    data = {
        'url': webhook_url,
        'allowed_updates': ["message", "callback_query"]
    }
    
    print(f"🔗 Setting webhook to: {webhook_url}")
    
    try:
        response = requests.post(url, data=data)
        result = response.json()
        
        if result.get('ok'):
            print("✅ Webhook setup successful!")
            print(f"📝 Description: {result.get('description', 'N/A')}")
            return True
        else:
            print(f"❌ Webhook setup failed: {result.get('description', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Error setting webhook: {e}")
        return False

def check_webhook():
    """Check current webhook status"""
    if not BOT_TOKEN:
        print("❌ Bot token not configured")
        return
    
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getWebhookInfo"
    
    try:
        response = requests.get(url)
        result = response.json()
        
        if result.get('ok'):
            webhook_info = result['result']
            print("\n📊 Current Webhook Status:")
            print(f"🔗 URL: {webhook_info.get('url', 'Not set')}")
            print(f"📥 Pending updates: {webhook_info.get('pending_update_count', 0)}")
            print(f"🔒 Has certificate: {webhook_info.get('has_custom_certificate', False)}")
            
            if webhook_info.get('last_error_date'):
                print(f"❌ Last error: {webhook_info.get('last_error_message', 'Unknown')}")
        else:
            print(f"❌ Failed to get webhook info: {result.get('description', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Error checking webhook: {e}")

if __name__ == '__main__':
    print("🤖 Telegram Bot Webhook Setup")
    print("=" * 40)
    
    # Check current status
    check_webhook()
    
    # Setup webhook
    print("\n🔧 Setting up webhook...")
    if setup_webhook():
        print("\n✅ Bot is ready to receive messages!")
        print("📱 You can now test your bot on Telegram")
    else:
        print("\n❌ Webhook setup failed. Please check the logs.")
    
    # Check final status
    print("\n" + "=" * 40)
    check_webhook()