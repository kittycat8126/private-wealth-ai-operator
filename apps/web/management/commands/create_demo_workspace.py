"""Create a synthetic demo workspace and users for local manual testing. Passwords are random, printed once."""
import secrets

from django.contrib.auth import get_user_model
from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.tenancy.models import DataClass, Membership, Role, Workspace


class Command(BaseCommand):
    help = "Create a demo workspace (data class synthetic) with an owner, a member and a viewer."

    @transaction.atomic
    def handle(self, *args, **options):
        if settings.DB_MODE != "owner":
            raise CommandError("Run this with DB_MODE=owner: the app role cannot write users or memberships.")
        User = get_user_model()
        suffix = secrets.token_hex(2)
        ws = Workspace.objects.create(name=f"Demo family {suffix}", data_class=DataClass.SYNTHETIC)
        self.stdout.write(f"Workspace: {ws.name}  id={ws.id}  data_class=synthetic")
        for role in (Role.OWNER, Role.MEMBER, Role.VIEWER):
            username = f"demo-{role.value}-{suffix}"
            password = secrets.token_urlsafe(12)
            validate_password(password)
            user = User.objects.create_user(username=username, password=password)
            Membership.objects.create(user=user, workspace=ws, role=role.value)
            self.stdout.write(f"  {role.value:7} username={username}  password={password}  (shown once, fake)")
