import cv2
import numpy as np
import requests
import sys
from cloud_client import SecureBiometricsClient

if len(sys.argv) > 1 and sys.argv[1] == 'local':
    BASE_URL = "http://127.0.0.1:8000/api/biometrics"
else:
    BASE_URL = "http://biometrics-env.eba-wvrjjvz3.ap-south-1.elasticbeanstalk.com/api/biometrics"
THRESHOLD = 0.0015   # optional (for confidence)

client = SecureBiometricsClient()


def extract_vector(image_path):
    img = cv2.imread(image_path, 0)
    if img is None:
        return None

    orb = cv2.ORB_create(nfeatures=500)

    keypoints, descriptors = orb.detectAndCompute(img, None)

    if descriptors is None:
        return None

    vector = descriptors.flatten().astype(float)

    # Fix size to 256
    if len(vector) < 256:
        vector = np.pad(vector, (0, 256 - len(vector)))
    else:
        vector = vector[:256]

    norm = np.linalg.norm(vector)
    if norm == 0:
        return vector

    return vector / norm


# 🔹 INPUT
image_path = input("Enter image path: ").strip()

vector = extract_vector(image_path)

if vector is None:
    print("❌ No features found")
    exit()

# 🔹 ENCRYPT
encrypted_query = [float(x) for x in client.encrypt_template(vector)]

# 🔹 SEND TO CLOUD
response = requests.post(
    BASE_URL + "/identify/",
    json={"query": encrypted_query}
)

if response.status_code != 200:
    print("❌ Server Error:", response.text)
    exit()

distances = response.json()["distances"]

print("\n🔍 Decrypted distances:")
for user, enc_dist in distances.items():
    d = client.decrypt_distance(enc_dist)
    print(f"{user}: {d}")


# 🔥 FIND CLOSEST MATCH
best_user = min(distances, key=lambda u: client.decrypt_distance(distances[u]))
best_dist = client.decrypt_distance(distances[best_user])

print("\n🔥 FINAL RESULT")
print(f"👤 Identified as: {best_user}")
print(f"📏 Distance: {best_dist}")


# 🔹 OPTIONAL: confidence check
if best_dist < THRESHOLD:
    print("✅ CONFIDENT MATCH")
else:
    print("⚠️ LOW CONFIDENCE (may be unknown user)")