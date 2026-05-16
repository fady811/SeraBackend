import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sera_backend.settings.dev')
django.setup()

from users.models import User
from django.utils import timezone

# Get the last user
u = User.objects.last()

print(f'Email: {u.email}')
print(f'OTP Code: "{u.otp_code}"')
print(f'OTP Expiry: {u.otp_expiry}')
print(f'Is Verified: {u.isEmailVerified}')
print(f'Time Now: {timezone.now()}')

if u.otp_expiry:
    print(f'Is Expired: {timezone.now() > u.otp_expiry}')
else:
    print('No expiry set')
