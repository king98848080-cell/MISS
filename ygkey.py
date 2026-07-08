import hashlib
import base64
import time  # time module ကို အသစ်ထည့်ထားသည်
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

def _calculate_seconds(val, unit):
    if unit == 'm': return val * 60
    if unit == 'h': return val * 3600
    if unit == 'd': return val * 86400
    return 0

def encrypt_voucher(voucher_code, hwid, duration_str, secret_key="yg224228"):
    """ 
    Voucher Code နှင့် Expiry Timestamp ကို ပေါင်းစပ်ပြီး 
    Target HWID အခြေခံကာ AES ဖြင့် ပိတ်ပေးသည့်စနစ်
    """
    try:
        # ဥပမာ duration_str = "30m" -> val=30, unit='m'
        val = int(duration_str[:-1])
        unit = duration_str[-1].lower()
        seconds = _calculate_seconds(val, unit)
    except:
        print("[❌] တရားမဝင်သော သက်တမ်းပုံစံ ဖြစ်နေသည်။ Format ဥပမာ: 30m, 2h, 1d")
        return None

    # သက်တမ်းကုန်မည့် Unix Timestamp အား တွက်ချက်ခြင်း
    expiry_timestamp = time.time() + seconds
    
    # 🌟 [CRITICAL PACKING] Voucher နှင့် Expiry ကို | ဖြင့် ပေါင်းစပ်ခြင်း
    # ဥပမာ payload = "WIFI-FREE-999|1785577000.0"
    payload = f"{voucher_code}|{expiry_timestamp}"

    # Target ရဲ့ HWID နှင့် password key ကို ပေါင်းပြီး 32-byte AES Key ထုတ်ယူခြင်း
    combined_key = hashlib.sha256((hwid + secret_key).encode()).digest()
    iv = hashlib.md5(secret_key.encode()).digest()
    
    cipher = AES.new(combined_key, AES.MODE_CBC, iv)
    padded_data = pad(payload.encode(), AES.block_size)
    encrypted_bytes = cipher.encrypt(padded_data)
    
    return base64.b64encode(encrypted_bytes).decode()


if __name__ == "__main__":
    print("┌────────────────────────────────────────┐")
    print("│      YOURGOD VOUCHER ENCODER TOOL      │")
    print("└────────────────────────────────────────┘\n")
    
    target_hwid = input("Enter USER Device HWID (e.g., MSC-XXXX): ").strip()
    raw_voucher = input("Enter Plain Voucher Code to Encode: ").strip()
    
    # 🌟 သက်တမ်း သတ်မှတ်ခိုင်းခြင်း
    duration = input("Enter Duration (e.g., 30m, 2h, 1d): ").strip()
    
    if target_hwid and raw_voucher and duration:
        encrypted_res = encrypt_voucher(raw_voucher, target_hwid, duration)
        if encrypted_res:
            print("\n[💎] ENCRYPTED VOUCHER STRING :")
            print(encrypted_res)
            print("\n──────────────────────────────────────────")
    else:
        print("\n[❌] Error: ဒေတာ ဖြည့်သွင်းမှု လိုအပ်နေပါသည်။")
