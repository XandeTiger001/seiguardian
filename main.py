import os
import requests
from dotenv import load_dotenv
from wallet_analyzer import analyze_wallet_risk

# Load environment variables
load_dotenv()

# Settings
WALLET = os.getenv("WALLET_ADDRESS")
SEI_API = "https://sei-api.lavenderfive.com"

def get_wallet_balance(address):
    """Get your wallet balance from Sei Network"""
    url = f"{SEI_API}/cosmos/bank/v1beta1/balances/{address}"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        balances = data.get("balances", [])
        return balances
    else:
        print(f"Erro: {response.status_code}")
        return []

def get_recent_txs(address, limit=5):
    """Get the latest transactions from the wallet"""
    url = f"{SEI_API}/cosmos/tx/v1beta1/txs"
    params = {
        "events": f"transfer.sender='{address}'",
        "pagination.limit": limit
    }
    response = requests.get(url, params=params)
    if response.status_code == 200:
        data = response.json()
        txs = data.get("txs", [])
        simplified = []
        for tx in txs:
            fee = tx.get("auth_info", {}).get("fee", {}).get("amount", [{}])[0].get("amount", "0")
            height = tx.get("height")
            simplified.append({
                "height": height,
                "fee": f"{int(fee)/1e6:.6f} SEI",
                "msgs": len(tx.get("body", {}).get("messages", []))
            })
        return simplified
    return []

if __name__ == "__main__":
    print("🔍 SeiGuardian - DeFi Wallet Analysis\n")
    print(f"Analyzing wallet: {WALLET}\n")

    # 1. Saldo
    balances = get_wallet_balance(WALLET)
    print("💰 Balance:")
    if balances:
        for coin in balances:
            amount = int(coin["amount"]) / 1_000_000
            print(f"  - {amount:.6f} {coin['denom']}")
    else:
        print("  No balance API error")

    # 2. Transações recentes
    txs = get_recent_txs(WALLET)
    print(f"\n🔄 latest {len(txs)} transactions:")
    for i, tx in enumerate(txs, 1):
        print(f"  {i}. Block {tx['height']} | Rate: {tx['fee']} | {tx['msgs']} Message")

    # 3. Análise de risco com IA
    print("\n🤖 Sending data for risk analysis with AI...\n")
    result = analyze_wallet_risk(balances, txs)
    print("📋 RESULT OF RISK ANALYSIS:")
    print(result)