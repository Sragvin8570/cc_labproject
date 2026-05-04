import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import EncryptedTemplate

def _compute_distance(vec1, vec2):
    # Blind distance calculation over the encrypted feature vectors.
    return sum((float(v1) - float(v2)) ** 2 for v1, v2 in zip(vec1, vec2))

@csrf_exempt
def store_template(request):
    """ API endpoint for Data Owner to securely store encrypted biometric templates. """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_name = data.get('user_name')
            template = data.get('template')

            if not user_name or not template:
                return JsonResponse({"error": "Missing user_name or template configuration"}, status=400)

            # Store blindly
            record, created = EncryptedTemplate.objects.update_or_create(
                user_name=user_name,
                defaults={'encrypted_data': template}
            )
            return JsonResponse({"message": f"Successfully stored encrypted template for {user_name}."}, status=201)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "POST required"}, status=405)

@csrf_exempt
def identify(request):
    """ API endpoint for Client to securely find closest biometric match. """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            encrypted_query = data.get('query')

            if not encrypted_query:
                return JsonResponse({"error": "Missing encrypted query"}, status=400)

            results = {}
            for record in EncryptedTemplate.objects.all():
                # Cloud server computes the result without ever decrypting
                dist = _compute_distance(record.encrypted_data, encrypted_query)
                results[record.user_name] = dist

            return JsonResponse({"distances": results}, status=200)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "POST required"}, status=405)
