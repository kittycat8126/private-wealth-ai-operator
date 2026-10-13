"""Test settings. Tests connect as the OWNER (test DB creation needs CREATEDB and DDL);
RLS tests switch to the app role with SET ROLE (see tests/conftest.py)."""
import os
import tempfile
from pathlib import Path

os.environ["DB_MODE"] = "owner"
from .settings import *  # noqa: E402,F401,F403

DEBUG = False
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]  # speed only, tests only
DOCUMENT_STORE = Path(tempfile.mkdtemp(prefix="wealthops-test-docs-"))
ALLOWED_HOSTS = ["testserver", "localhost"]

# Own test database name so parallel runs by different engineers do not collide.
DATABASES["default"]["TEST"] = {"NAME": "test_wealthops_app_tests"}
