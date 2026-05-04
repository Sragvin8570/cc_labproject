import random

class SecureBiometrics:
    """
    Demonstrates a basic Asymmetric Scalar-product-preserving Encryption (ASPE) scheme.
    This is the foundational logic used in fast, secure cloud biometric identification schemes.
    It allows the Cloud Server to compute identical distances/similarities on ENCRYPTED 
    data without ever seeing the raw biometric features.
    """
    def __init__(self, vector_size):
        self.vector_size = vector_size
        # The Secret Key is a random invertible matrix (and a random scalar)
        # For simplicity, we just use a basic randomized scalar and transformation
        # To keep this script dependency-free (no numpy), we use a simplified vector projection.
        self.secret_scalar = random.uniform(1.5, 5.0)
        self.secret_vector = [random.uniform(-1, 1) for _ in range(vector_size)]

    def encrypt_database_template(self, template):
        """
        Data Owner encrypts the biometric template before sending to Cloud.
        """
        # Obfuscate the template: T_enc = T_raw * scalar + secret_vector
        return [(t * self.secret_scalar) + s for t, s in zip(template, self.secret_vector)]

    def encrypt_query(self, query):
        """
        Client encrypts their biometric probe/query before sending to Cloud.
        """
        # For secure distance computation, the query is also obfuscated.
        return [(q * self.secret_scalar) + s for q, s in zip(query, self.secret_vector)]
        
    @staticmethod
    def _compute_distance(vec1, vec2):
        """Helper Euclidean distance (squared)"""
        return sum((v1 - v2) ** 2 for v1, v2 in zip(vec1, vec2))

    def decrypt_distance(self, encrypted_distance):
        """
        Data Owner decrypts the distance computed by the Cloud Server.
        Since D_enc = sum( (T_enc - Q_enc)^2 ) = sum( (T*scalar - Q*scalar)^2 ) = scalar^2 * sum( (T-Q)^2 )
        We just divide by scalar^2 to get the real distance!
        """
        return encrypted_distance / (self.secret_scalar ** 2)


class CloudServer:
    def __init__(self):
        self.encrypted_database = {}

    def store_template(self, user_name, encrypted_template):
        self.encrypted_database[user_name] = encrypted_template

    def secure_identify(self, encrypted_query):
        """
        The Cloud Server calculates distances between the query and all templates
        using ONLY the encrypted data. It does NOT know the secret key.
        """
        results = {}
        for user_name, enc_template in self.encrypted_database.items():
            # Cloud computes the squared Euclidean distance blindly!
            dist = SecureBiometrics._compute_distance(enc_template, encrypted_query)
            results[user_name] = dist
        return results


if __name__ == "__main__":
    print("-" * 60)
    print("BIOMETRIC IDENTIFICATION ON THE CLOUD: SECURE & FAST")
    print("-" * 60)

    # 1. Initialization (Run by Data Owner)
    vector_size = 3
    crypto_system = SecureBiometrics(vector_size)

    raw_database = {
        "Alice": [0.5, 0.2, 0.9],
        "Bob":   [0.1, 0.8, 0.3],
        "Eve":   [0.7, 0.5, 0.5]
    }

    # 2. Encrypt Database (Data Owner -> Cloud Server)
    cloud = CloudServer()
    print("\n1. Data Owner encrypting and uploading templates to Cloud...")
    for user, template in raw_database.items():
        enc_template = crypto_system.encrypt_database_template(template)
        cloud.store_template(user, enc_template)
        print(f"   Stored {user}'s Encrypted Template: {[round(x, 2) for x in enc_template]}")

    # 3. Encrypt Query (Client -> Cloud Server)
    query_raw = [0.52, 0.19, 0.88] # This is very close to Alice's biometrics
    print(f"\n2. Client issues a biometric query (raw): {query_raw}")
    enc_query = crypto_system.encrypt_query(query_raw)
    print(f"   Client sends encrypted query to cloud: {[round(x, 2) for x in enc_query]}")

    # 4. Secure Identification (Run by Cloud Server)
    print("\n3. Cloud Server computing distances on ENCRYPTED data...")
    cloud_results = cloud.secure_identify(enc_query)
    for user, dist in cloud_results.items():
        print(f"   Cloud computed distance for {user}: {round(dist, 4)}")

    # 5. Decrypt Results (Run by Data Owner or Client)
    print("\n4. Client/Data Owner decrypts the distances to find the match...")
    best_match = None
    min_dist = float('inf')

    for user, enc_dist in cloud_results.items():
        real_dist = crypto_system.decrypt_distance(enc_dist)
        print(f"   Real decrypted distance for {user}: {round(real_dist, 4)}")
        if real_dist < min_dist:
            min_dist = real_dist
            best_match = user

    print(f"\n>>> IDENTIFICATION RESULT: Recognized as {best_match} <<<")
    print("-" * 60)
