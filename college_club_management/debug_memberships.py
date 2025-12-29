#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'college_club_management.settings')
django.setup()

from clubs.models import Club, ClubMembership
from accounts.models import User

# Check all users
print("=== ALL USERS ===")
users = User.objects.all()
for user in users:
    print(f"  {user.username} - Role: {user.role}")

# Check all clubs
print("\n=== ALL CLUBS ===")
clubs = Club.objects.all()
for club in clubs:
    print(f"  {club.name} (ID: {club.id}) - Leader: {club.leader.username if club.leader else 'None'}")

# Check all memberships
print("\n=== ALL MEMBERSHIPS ===")
memberships = ClubMembership.objects.all()
for m in memberships:
    print(f"  User: {m.user.username} | Club: {m.club.name} | Status: {m.status}")

# Check specifically for savi88 and KalaManch
print("\n=== SAVI88 & KALAMANCH CHECK ===")
try:
    savi88 = User.objects.get(username='savi88')
    kalamanch = Club.objects.get(name='KalaManch')
    membership = ClubMembership.objects.filter(user=savi88, club=kalamanch).first()
    if membership:
        print(f"✓ Found membership: Status = {membership.status}")
    else:
        print("✗ No membership found between savi88 and KalaManch")
except User.DoesNotExist:
    print("✗ User 'savi88' not found")
except Club.DoesNotExist:
    print("✗ Club 'KalaManch' not found")

# Check who is the leader of KalaManch
print("\n=== KALAMANCH LEADER ===")
try:
    kalamanch = Club.objects.get(name='KalaManch')
    shravW = User.objects.get(username='shravW')
    print(f"KalaManch leader: {kalamanch.leader.username if kalamanch.leader else 'None'}")
    print(f"Is shravW the leader? {kalamanch.leader == shravW}")
except:
    print("Error checking leader")
