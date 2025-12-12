import requests
import sys

BASE_URL = "http://127.0.0.1:5000"

def run_verify():
    s = requests.Session()
    
    # 1. Register/Login (User might exist)
    print("Attempting to Register/Login...")
    try:
        r = s.post(f"{BASE_URL}/register", data={
            "username": "pivot_user",
            "password": "password"
        })
        r = s.post(f"{BASE_URL}/login", data={
            "username": "pivot_user",
            "password": "password"
        })
    except Exception as e:
        print(f"Error connecting: {e}")
        sys.exit(1)
        
    # 2. Calculate Quote (New Product Logic)
    print("Submitting Quote (OMS + Ecomm + 5% Discount)...")
    # OMS (800k) + Ecomm (600k) + Base (100k) = 1.5M
    # Discount 5% = 75k
    # Net = 1.425M
    r = s.post(f"{BASE_URL}/calculate", data={
        "customer_name": "Pivot Corp",
        "years": 1,
        "discount": 5,
        "products": ["oms", "ecomm"] # Multi-value form data
    })
    
    # 3. Verify Result
    print("Verifying Result...")
    r = s.get(f"{BASE_URL}/dashboard")
    
    if "Pivot Corp" not in r.text:
       print("FAILED: Quote Name not found.")
       sys.exit(1)
       
    # Expected TCV: 1,425,000.00
    if "1,425,000.00" not in r.text:
        print("FAILED: Expected TCV 1,425,000.00 not found.")
        print(r.text[:1000]) # Debug
        sys.exit(1)
        
    print("SUCCESS: Product Pricing Verified.")

if __name__ == "__main__":
    run_verify()
