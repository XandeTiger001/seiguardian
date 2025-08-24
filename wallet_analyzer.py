import requests

def analyze_wallet_risk(balances, transactions):
    """Risk analysis using the hugging face model"""
    
    # Prepare data
    if balances:
        balance_str = "\n".join([f"{int(b['amount'])/1e6:.6f} {b['denom']}" for b in balances])
    else:
        balance_str = "No balance"

    if transactions:
        tx_str = "\n".join([f"Block {t['height']}, Rate: {t['fee']}, Msgs: {t['msgs']}" for t in transactions])
    else:
        tx_str = "No recent transactions"

    prompt = f"""
    Review this DeFi wallet on Sei Network:

    Balance: {balance_str}
    Recent transactions: {tx_str}

    Say:
    1. Risk: Low, Medium, or High
    2. Brief Reason
    3. A Recommendation

    Format:
    Risk: Medium
    Reason: High concentration in one token.
    Recommendation: Diversify your portfolio.
    """

    # Use the free Hugging Face template
    API_URL = "https://api-inference.huggingface.co/models/gpt2"
    headers = {"Authorization": "Bearer null"}

    try:
        response = requests.post(API_URL, headers=headers, json={"inputs": prompt})
        if response.status_code == 200:
            text = response.json()[0]["generated_text"]
            return extract_risk_section(text)
        else:
            return fallback_analysis(balances, transactions)  #  Use "transactions", no "txs"
    except Exception as e:
        return fallback_analysis(balances, transactions)  #  Right here

def extract_risk_section(text):
    """Extract the relevant part of the answer"""
    lines = text.strip().split("\n")
    result = []
    for line in lines:
        line = line.strip()
        if line.startswith("Risk:") or line.startswith("Reason:") or line.startswith("Recommendation:"):
            result.append(line)
            if len(result) == 3:
                break
    if len(result) >= 3:
        return "\n".join(result)
    else:
        return fallback_analysis([], [])  # Safe fallback

def fallback_analysis(balances, transactions):
    """Simple analysis if AI fails"""
    total_usei = 0
    for b in balances:
        if b["denom"] in ["usei", "upersia"]:
            total_usei += int(b["amount"])

    total_usei /= 1e6  # For SEI

    num_txs = len(transactions)

    if total_usei < 0.5:
        return """
Risk: High
Reason: Very low SEI balance, may not be able to pay fees.
Recommendation: Maintain at least 0.5 SEI to operate on the network.
        """.strip()
    elif num_txs > 20:
        return """
Risk: Medium
Reason: Many recent transactions, possibly interactions with unknown contracts.
Recommendation: Review the contracts you interact with.
        """.strip()
    else:
        return """
Risk: Low
Reason: Reasonable balance and few transactions.
Recommendation: Continue monitoring for new interactions.
        """.strip()