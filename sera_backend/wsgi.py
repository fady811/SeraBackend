"""
WSGI config for sera_backend project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sera_backend.settings.dev')

# For PythonAnywhere deployment:
# 1. Point the Web App's "WSGI configuration file" to this file.
# 2. Update the DJANGO_SETTINGS_MODULE to 'sera_backend.settings.prod' in PythonAnywhere Web settings.
# 3. application = get_wsgi_application()

application = get_wsgi_application()

