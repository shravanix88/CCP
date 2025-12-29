#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'college_club_management.settings')
django.setup()

from clubs.models import Club

# Delete Sports Club and Tech Club
clubs_to_delete = ['Sports Club', 'Tech Club']

for club_name in clubs_to_delete:
    try:
        club = Club.objects.get(name=club_name)
        club.delete()
        print(f"✓ Deleted club: {club_name}")
    except Club.DoesNotExist:
        print(f"❌ Club not found: {club_name}")

# Show remaining clubs
remaining = Club.objects.all()
print(f"\nRemaining clubs: {remaining.count()}")
for club in remaining:
    print(f"  - {club.name}")
