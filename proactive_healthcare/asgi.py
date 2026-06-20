"""
ASGI config for proactive_healthcare project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'proactive_healthcare.settings'
)

application = get_asgi_application()