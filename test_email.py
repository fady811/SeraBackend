import os
import django
from django.core.mail import send_mail
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sera_backend.settings.dev')
django.setup()

print("--- Email Settings ---")
print(f"BACKEND: {settings.EMAIL_BACKEND}")
print(f"HOST: {settings.EMAIL_HOST}")
print(f"USER: {settings.EMAIL_HOST_USER}")
print(f"PORT: {settings.EMAIL_PORT}")
print(f"TLS: {settings.EMAIL_USE_TLS}")
# print(f"SSL: {settings.EMAIL_USE_SSL}") # Check if exists
print(f"FROM: {settings.DEFAULT_FROM_EMAIL}")

print("\n--- Testing send_mail ---")
try:
    res = send_mail(
        'SERA Test Email', 
        'This is a test email from the SERA application shell.', 
        settings.DEFAULT_FROM_EMAIL, 
        ['Seramaayy@gmail.com'], 
        fail_silently=False
    )
    print(f"SUCCESS: {res} email(s) sent.")
except Exception as e:
    print(f"FAILED: {e}")
    import traceback
    traceback.print_exc()
