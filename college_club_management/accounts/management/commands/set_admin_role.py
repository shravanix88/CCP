from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Set admin role for all superusers'

    def handle(self, *args, **options):
        superusers = User.objects.filter(is_superuser=True)
        updated_count = 0
        
        for user in superusers:
            if user.role != 'admin':
                user.role = 'admin'
                user.save()
                updated_count += 1
                self.stdout.write(self.style.SUCCESS(f'✓ Set admin role for {user.username}'))
        
        if updated_count == 0:
            self.stdout.write(self.style.WARNING('No superusers needed updating'))
        else:
            self.stdout.write(self.style.SUCCESS(f'\nTotal updated: {updated_count}'))
