"""
WSGI config for proactive_healthcare project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'proactive_healthcare.settings'
)

application = get_wsgi_application()