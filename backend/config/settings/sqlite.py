"""Desarrollo local y diagnóstico aislado con SQLite, sin servidor MySQL.

Uso en Windows:
    python manage.py runserver --settings=config.settings.sqlite
    python manage.py migrate --settings=config.settings.sqlite

Este perfil no debe usarse en producción. La configuración oficial local y
de pruebas continúa siendo MySQL mediante config.settings.local.
"""
from .base import *  # noqa: F401,F403

DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver"]
