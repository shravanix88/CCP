#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'college_club_management.settings')
django.setup()

from clubs.models import Feedback, Report

# Find all feedback
feedback_items = Feedback.objects.all()
print('=== All Feedback Items ===')
for f in feedback_items:
    print(f'ID: {f.id}, Title: {f.title}, Type: {f.type}, Created: {f.created_at}')

# Delete the most recent one (the incorrectly saved report)
if feedback_items.exists():
    latest = feedback_items.last()
    print(f'\nDeleting feedback ID {latest.id} - "{latest.title}"')
    latest.delete()
    print('✓ Deleted successfully!')
    print(f'Remaining feedback items: {Feedback.objects.count()}')
else:
    print('\nNo feedback items found.')

# Show reports
print('\n=== All Reports ===')
reports = Report.objects.all()
for r in reports:
    print(f'ID: {r.id}, Title: {r.title}, Type: {r.type}, Activity: {r.activity}')
if not reports.exists():
    print('No reports found.')
