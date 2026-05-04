import requests
import json

class SecureBiometricsClient:
    """ Mobile phone/client application holding the secret key. """
    def __init__(self):
        self.secret_scalar = 3.14159  # Private Key
        self.secret_vector = [0.5] * 128  # Private Key

    def encrypt_template(self, template):
        """ Encrypt before broadcasting to cloud URL. """
        return [(t * self.secret_scalar) + s for t, s in zip(template, self.secret_vector)]

    def decrypt_distance(self, encrypted_distance):
        """ Recover actual euclidean difference. """
        return encrypted_distance / (self.secret_scalar ** 2)

import sys

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == 'local':
        SERVER_URL = "http://127.0.0.1:8000/api/biometrics"
    else:
        SERVER_URL = "http://biometrics-env.eba-wvrjjvz3.ap-south-1.elasticbeanstalk.com/api/biometrics"
    client_crypto = SecureBiometricsClient()

    print("="*50)
    print("REAL CLOUD BIOMETRICS: CLIENT APP LOGS")
    print("="*50)
    
    # --- PHASE 1: Data Owner stores templates in the cloud ---
    print("\n[PHASE 1] Uploading Database...")
    database = {
        "Alice": [0.5, 0.2, 0.9],
        "Bob":   [0.1, 0.8, 0.3],
        "Eve":   [0.7, 0.5, 0.5]
    }
    
    try:
        requests.get(SERVER_URL.replace("/api/biometrics", "")) # Just test if server is alive
    except requests.exceptions.ConnectionError:
        print("ERROR: Django server is not running!")
        print("Please run `python manage.py runserver` first.")
        exit(1)

    for user, template in database.items():
        enc_template = client_crypto.encrypt_template(template)
        response = requests.post(f"{SERVER_URL}/store/", json={
            "user_name": user,
            "template": enc_template
        })
        print(f" > HTTP POST /store/ -> {response.status_code}")

    # --- PHASE 2: Client searches the database securely ---
    query_raw = [0.52, 0.19, 0.88] # Very close to Alice
    print(f"\n[PHASE 2] Identifying query: {query_raw}")
    enc_query = client_crypto.encrypt_template(query_raw)
    
    print(" > Sending Encrypted Request to Cloud Database...")
    response = requests.post(f"{SERVER_URL}/identify/", json={"query": enc_query})
    
    if response.status_code == 200:
        encrypted_distances = response.json().get("distances", {})
        
        print("\n[CLOUD RESPONSE] Encrypted Distances Received:")
        for user, enc_dist in encrypted_distances.items():
            print(f"    - {user}: {enc_dist}")
            
        print("\n[PHASE 3] Local Client Decrypts Results:")
        best_match = None
        min_dist = float('inf')
        for user, enc_dist in encrypted_distances.items():
            true_dist = client_crypto.decrypt_distance(enc_dist)
            print(f"    - {user}: {true_dist:.5f}")
            if true_dist < min_dist:
                min_dist = true_dist
                best_match = user
        
        print(f"\n[SUCCESS] SECURE MATCH FOUND: {best_match}")
    else:
        print(f"Failed to query server: {response.text}")
