#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'college_club_management.settings')
django.setup()

from clubs.models import Club

# List all clubs
clubs = Club.objects.all()
print(f"Total clubs: {clubs.count()}\n")

for i, club in enumerate(clubs):
    print(f"{i+1}. {club.name} (ID: {club.id}, Active: {club.is_active})")

# Ask user which ones to keep
print("\nWhich clubs should we keep? (Enter the numbers separated by comma)")
print("Example: 1,2,3")

# For now, let's just show them and let them tell us which to delete
