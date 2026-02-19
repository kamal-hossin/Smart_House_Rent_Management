from django.core.management.base import BaseCommand
from rent_app.models import Category, User
from django.contrib.auth import get_user_model

class Command(BaseCommand):
    help = 'Create initial data for the application'

    def handle(self, *args, **kwargs):
        # Create categories
        categories = [
            'Apartment',
            'House',
            'Villa',
            'Condo',
            'Townhouse',
            'Duplex',
        ]
        
        for category_name in categories:
            category, created = Category.objects.get_or_create(
                name=category_name,
                defaults={'description': f'Properties in {category_name.lower()} category'}
            )
            if created:
                self.stdout.write(f'Created category: {category_name}')
            else:
                self.stdout.write(f'Category already exists: {category_name}')
        
        # Create admin user if doesn't exist
        User = get_user_model()
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin123',
                first_name='Admin',
                last_name='User',
                is_verified=True,
                role='admin'
            )
            self.stdout.write(self.style.SUCCESS('Successfully created admin user'))
        else:
            self.stdout.write('Admin user already exists')
        
        self.stdout.write(self.style.SUCCESS('Initial data creation completed!'))