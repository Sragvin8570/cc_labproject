import cv2
import numpy as np
import os
import requests
import sys
from cloud_client import SecureBiometricsClient

if len(sys.argv) > 1 and sys.argv[1] == 'local':
    BASE_URL = "http://127.0.0.1:8000/api/biometrics"
else:
    BASE_URL = "http://biometrics-env.eba-wvrjjvz3.ap-south-1.elasticbeanstalk.com/api/biometrics"
DATASET_PATH = "dataset/Real"

client = SecureBiometricsClient()

# 🔹 Map dataset IDs → names (edit as you like)
id_to_name = {
    "1": "lohith",
    "2": "rahul",
    "3": "sai",
    "4": "arjun"
}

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


for root, dirs, files in os.walk(DATASET_PATH):
    for file in files:
        path = os.path.join(root, file)

        vector = extract_vector(path)
        if vector is None:
            continue

        encrypted = [float(x) for x in client.encrypt_template(vector)]

        # 🔥 PERSON-LEVEL NAME (ALL samples of same person → same name)
        parts = file.split("_")
        person_id = parts[0]
        user_name = id_to_name.get(person_id, person_id)

        res = requests.post(
            BASE_URL + "/store/",
            json={
                "user_name": user_name,
                "template": encrypted
            }
        )

        print(f"{file} -> {res.status_code}")