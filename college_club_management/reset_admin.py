#!/usr/bin/env python
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'college_club_management.settings')
sys.path.insert(0, os.path.dirname(__file__))

django.setup()

from accounts.models import User

try:
    user = User.objects.get(username='admin')
    user.set_password('admin')
    user.is_staff = True
    user.is_superuser = True
    user.save()
    print("✓ Admin user password reset to 'admin'")
    print("✓ Username: admin")
    print("✓ Password: admin")
except User.DoesNotExist:
    print("Admin user doesn't exist. Creating one...")
    user = User.objects.create_superuser(username='admin', email='admin@college.com', password='admin')
    user.is_staff = True
    user.save()
    print("✓ Admin user created")
    print("✓ Username: admin")
    print("✓ Password: admin")
