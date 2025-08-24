# bot.py
import requests
import os
from dotenv import load_dotenv
from main import get_wallet_balance, get_recent_txs, analyze_wallet_risk

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
WALLET = os.getenv("WALLET_ADDRESS")
SEI_LINK = f"https://www.seiscan.app/sei-testnet/account/{WALLET}"

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": "@seiguardian_alerts", 
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": False
    }
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            print("✅ Message sent on Telegram")
        else:
            print(f"❌ Error sending: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Failed to send: {e}")
def run_bot():
    print("🚀 SeiGuardian Bot started...")
    
    # Collect data
    balances = get_wallet_balance(WALLET)
    txs = get_recent_txs(WALLET)
    
    # Rysk analysis
    risk_report = analyze_wallet_risk(balances, txs)
    
    message = f"""
🚨 *Wallet security Alert* 🚨

Wallet: `{WALLET[:10]}...{WALLET[-6:]}`

*balance:*
"""
    if balances:
        for b in balances:
            amount = int(b['amount']) / 1e6
            message += f"• {amount:.6f} {b['denom']}\n"
    else:
        message += "• No balance in the API\n"

    message += f"""

*recent transactions:* {len(txs)}

{risk_report}

🔍 [See in SeiScan]({SEI_LINK})
    """

    # See in send to Telegram
    send_telegram_message(message)
    print("✅ Alert sent on Telegram!")

if __name__ == "__main__":
    run_bot()