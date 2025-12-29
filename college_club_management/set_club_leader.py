#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'college_club_management.settings')
django.setup()

from clubs.models import Club
from accounts.models import User

try:
    kalamanch = Club.objects.get(name='KalaManch')
    shravW = User.objects.get(username='shravW')
    
    print(f"Current KalaManch leader: {kalamanch.leader.username}")
    
    # Change the leader to shravW
    kalamanch.leader = shravW
    kalamanch.save()
    
    print(f"✓ KalaManch leader changed to: {kalamanch.leader.username}")
    
except Club.DoesNotExist:
    print("❌ Club 'KalaManch' not found")
except User.DoesNotExist:
    print("❌ User 'shravW' not found")
