import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'college_club_management.settings')
django.setup()

from clubs.models import Club
from accounts.models import User

try:
    club = Club.objects.get(name__iexact='KalaManch')
    leader = club.leader
    leader_username = leader.username if leader else "None"
    
    club.delete()
    print("✓ Club 'KalaManch' deleted successfully")
    
    if leader:
        leader.delete()
        print(f"✓ Club leader '{leader_username}' deleted successfully")
    
    print("\nDone! You can now start fresh with a new club.")
except Club.DoesNotExist:
    print("Club 'KalaManch' not found - already deleted or doesn't exist")
except Exception as e:
    print(f"Error: {str(e)}")
