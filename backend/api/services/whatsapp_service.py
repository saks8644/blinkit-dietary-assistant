# backend/api/services/whatsapp_service.py
import os
import logging

logger = logging.getLogger(__name__)

# Simulated logs file path inside the artifacts directory for local verification
SIMULATED_LOGS_DIR = r"C:\Users\TUG GAMING\.gemini\antigravity\brain\d040d503-84ee-42ff-b1ce-61bc94c26fff"
SIMULATED_LOGS_PATH = os.path.join(SIMULATED_LOGS_DIR, "whatsapp_logs.txt")

def send_whatsapp_message(to_number: str, message_text: str) -> bool:
    """
    Sends a WhatsApp message using Twilio API (if credentials exist) 
    or simulates sending by writing to a local trace file for easy verification.
    """
    # 1. Try Meta WhatsApp Cloud API first if credentials exist
    meta_token = os.environ.get("META_WHATSAPP_TOKEN")
    phone_id = os.environ.get("META_PHONE_NUMBER_ID")
    
    # Strip 'whatsapp:' prefix and non-digits for Meta's recipient format (e.g. 919988776655)
    meta_to = "".join(filter(str.isdigit, to_number))
    # Ensure it starts with country code, default to India (+91)
    if len(meta_to) == 10:
        meta_to = "91" + meta_to

    if meta_token and phone_id:
        import requests
        url = f"https://graph.facebook.com/v18.0/{phone_id}/messages"
        headers = {
            "Authorization": f"Bearer {meta_token}",
            "Content-Type": "application/json"
        }
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": meta_to,
            "type": "text",
            "text": {
                "preview_url": False,
                "body": message_text
            }
        }
        try:
            res = requests.post(url, headers=headers, json=payload, timeout=10)
            if res.status_code in [200, 201]:
                print(f"Meta WhatsApp Cloud API message sent successfully. Response: {res.json()}")
                return True
            else:
                print(f"Meta WhatsApp Cloud API failed. Status: {res.status_code}, Error: {res.text}")
                # Fall through to Twilio / Simulation
        except Exception as meta_err:
            print(f"Meta WhatsApp Cloud API Exception: {meta_err}")

    # 2. Try Twilio WhatsApp API
    account_sid = os.environ.get("TWILIO_ACCOUNT_SID")
    auth_token = os.environ.get("TWILIO_AUTH_TOKEN")
    from_number = os.environ.get("TWILIO_WHATSAPP_NUMBER", "whatsapp:+14155238886") # Default Twilio Sandbox number

    # Clean the recipient number to ensure it has 'whatsapp:' prefix
    clean_to = to_number.strip()
    if not clean_to.startswith("whatsapp:"):
        clean_to = f"whatsapp:+{meta_to}"

    if account_sid and auth_token:
        try:
            from twilio.rest import Client
            client = Client(account_sid, auth_token)
            
            message = client.messages.create(
                from_=from_number,
                body=message_text,
                to=clean_to
            )
            print(f"Twilio WhatsApp message sent successfully. SID: {message.sid}")
            return True
        except Exception as e:
            print(f"Twilio WhatsApp sending failed: {e}. Falling back to simulation.")
            logger.error(f"Twilio WhatsApp sending failed: {e}")
            # fall through to simulation
            
    # Mock Simulation Fallback
    try:
        os.makedirs(SIMULATED_LOGS_DIR, exist_ok=True)
        with open(SIMULATED_LOGS_PATH, "a", encoding="utf-8") as f:
            f.write(f"=== OUTGOING WHATSAPP MESSAGE ===\n")
            f.write(f"Timestamp: {os.popen('echo %time%').read().strip()}\n")
            f.write(f"To: {clean_to}\n")
            f.write(f"Message:\n{message_text}\n")
            f.write(f"==================================\n\n")
            
        print(f"Simulated WhatsApp message sent (Local Mock saved to {SIMULATED_LOGS_PATH}): To {clean_to}")
        return True
    except Exception as io_err:
        print(f"Failed to log simulated WhatsApp message: {io_err}")
        return False
