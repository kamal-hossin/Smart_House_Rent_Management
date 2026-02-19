from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class User(AbstractUser):
    """Custom User model with email verification and roles"""
    email = models.EmailField(unique=True)
    is_verified = models.BooleanField(default=False)
    role = models.CharField(
        max_length=20,
        choices=[('admin', 'Admin'), ('user', 'User')],
        default='user'
    )
    
    def __str__(self):
        return self.username
    
    def send_verification_email(self):
        """Send email verification link to user"""
        verification_url = settings.BASE_URL + reverse('verify_email', args=[self.id])
        subject = 'Verify your email address'
        message = f'Please click the following link to verify your email: {verification_url}'
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [self.email],
            fail_silently=False,
        )


class Category(models.Model):
    """Categories for rent advertisements"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Categories"


class Advertisement(models.Model):
    """House rent advertisement model"""
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('rented', 'Rented'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='advertisements')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='advertisements')
    rent_amount = models.DecimalField(max_digits=10, decimal_places=2)
    location = models.CharField(max_length=200)
    bedrooms = models.PositiveIntegerField()
    bathrooms = models.PositiveIntegerField()
    area = models.CharField(max_length=100)  # e.g., "1200 sq ft"
    image = models.ImageField(upload_to='advertisements/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return self.title
    
    def approve(self):
        """Approve the advertisement"""
        self.status = 'approved'
        self.approved_at = timezone.now()
        self.save()
    
    def reject(self):
        """Reject the advertisement"""
        self.status = 'rejected'
        self.save()
    
    def mark_as_rented(self):
        """Mark advertisement as rented"""
        self.status = 'rented'
        self.save()
    
    @property
    def average_rating(self):
        """Calculate average rating for this advertisement"""
        ratings = self.ratings.all()
        if ratings.exists():
            return round(sum(rating.rating for rating in ratings) / ratings.count(), 1)
        return 0
    
    @property
    def rating_count(self):
        """Count number of ratings"""
        return self.ratings.count()


class RentRequest(models.Model):
    """Rent request model"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]
    
    advertisement = models.ForeignKey(Advertisement, on_delete=models.CASCADE, related_name='rent_requests')
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rent_requests')
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.requester.username} - {self.advertisement.title}"
    
    def accept(self):
        """Accept this rent request"""
        # Reject all other pending requests for this advertisement
        RentRequest.objects.filter(
            advertisement=self.advertisement,
            status='pending'
        ).exclude(id=self.id).update(status='rejected')
        
        # Update this request to accepted
        self.status = 'accepted'
        self.responded_at = timezone.now()
        self.save()
        
        # Mark advertisement as rented
        self.advertisement.mark_as_rented()
    
    def reject(self):
        """Reject this rent request"""
        self.status = 'rejected'
        self.responded_at = timezone.now()
        self.save()


class Favorite(models.Model):
    """Favorite advertisements model"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    advertisement = models.ForeignKey(Advertisement, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'advertisement']
    
    def __str__(self):
        return f"{self.user.username} - {self.advertisement.title}"


class Rating(models.Model):
    """Rating and review model"""
    advertisement = models.ForeignKey(Advertisement, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ratings')
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    review = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['advertisement', 'user']
    
    def __str__(self):
        return f"{self.user.username} - {self.advertisement.title} ({self.rating}/5)"