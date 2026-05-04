from django.db import models

class EncryptedTemplate(models.Model):
    user_name = models.CharField(max_length=150, unique=True)
    encrypted_data = models.JSONField(help_text="Stores the encrypted feature vector as a list of floats.")

    def __str__(self):
        return f"Encrypted Template for {self.user_name}"
