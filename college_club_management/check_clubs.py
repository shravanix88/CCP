#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'college_club_management.settings')
django.setup()

from clubs.models import Club
from accounts.models import User

# Check existing clubs
clubs = Club.objects.all()
print(f"Total clubs in database: {clubs.count()}")
for club in clubs:
    print(f"  - {club.name} (is_active={club.is_active}, leader={club.leader})")

if clubs.count() == 0:
    print("\n⚠️  No clubs found! Creating test clubs...")
    
    # Get admin user to be the club leader
    try:
        admin = User.objects.get(username='admin')
        
        # Create KalaManch club
        kalamanch = Club.objects.create(
            name='KalaManch',
            description='A club for arts, music, and cultural activities',
            leader=admin,
            is_active=True
        )
        print(f"✓ Created club: {kalamanch.name}")
        
        # Create Tech Club
        tech_club = Club.objects.create(
            name='Tech Club',
            description='A community for tech enthusiasts and developers',
            leader=admin,
            is_active=True
        )
        print(f"✓ Created club: {tech_club.name}")
        
        # Create Sports Club
        sports_club = Club.objects.create(
            name='Sports Club',
            description='For all sports and fitness enthusiasts',
            leader=admin,
            is_active=True
        )
        print(f"✓ Created club: {sports_club.name}")
        
        print("\n✓ Clubs created successfully!")
    except User.DoesNotExist:
        print("❌ Admin user not found! Please create an admin user first.")
