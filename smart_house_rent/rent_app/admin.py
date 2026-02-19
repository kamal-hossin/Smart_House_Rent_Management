from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Category, Advertisement, RentRequest, Favorite, Rating


class CustomUserAdmin(UserAdmin):
    """Custom admin for User model"""
    list_display = ('username', 'email', 'role', 'is_verified', 'is_active', 'date_joined')
    list_filter = ('role', 'is_verified', 'is_active', 'date_joined')
    search_fields = ('username', 'email')
    readonly_fields = ('date_joined', 'last_login')
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('email', 'first_name', 'last_name')}),
        ('Permissions', {'fields': ('role', 'is_verified', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )


class AdvertisementAdmin(admin.ModelAdmin):
    """Admin for Advertisement model"""
    list_display = ('title', 'owner', 'category', 'rent_amount', 'status', 'created_at', 'approved_at')
    list_filter = ('status', 'category', 'bedrooms', 'bathrooms', 'created_at')
    search_fields = ('title', 'description', 'location')
    readonly_fields = ('created_at', 'updated_at', 'approved_at')
    actions = ['approve_advertisements', 'reject_advertisements']
    
    def approve_advertisements(self, request, queryset):
        """Approve selected advertisements"""
        for advertisement in queryset:
            advertisement.approve()
        self.message_user(request, f"{queryset.count()} advertisements approved.")
    approve_advertisements.short_description = "Approve selected advertisements"
    
    def reject_advertisements(self, request, queryset):
        """Reject selected advertisements"""
        for advertisement in queryset:
            advertisement.reject()
        self.message_user(request, f"{queryset.count()} advertisements rejected.")
    reject_advertisements.short_description = "Reject selected advertisements"


class RentRequestAdmin(admin.ModelAdmin):
    """Admin for RentRequest model"""
    list_display = ('advertisement', 'requester', 'status', 'created_at', 'responded_at')
    list_filter = ('status', 'created_at')
    search_fields = ('advertisement__title', 'requester__username')
    readonly_fields = ('created_at', 'responded_at')
    actions = ['accept_requests', 'reject_requests']
    
    def accept_requests(self, request, queryset):
        """Accept selected rent requests"""
        for rent_request in queryset:
            if rent_request.status == 'pending':
                rent_request.accept()
        self.message_user(request, f"{queryset.count()} rent requests accepted.")
    accept_requests.short_description = "Accept selected rent requests"
    
    def reject_requests(self, request, queryset):
        """Reject selected rent requests"""
        for rent_request in queryset:
            if rent_request.status == 'pending':
                rent_request.reject()
        self.message_user(request, f"{queryset.count()} rent requests rejected.")
    reject_requests.short_description = "Reject selected rent requests"


class FavoriteAdmin(admin.ModelAdmin):
    """Admin for Favorite model"""
    list_display = ('user', 'advertisement', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'advertisement__title')


class RatingAdmin(admin.ModelAdmin):
    """Admin for Rating model"""
    list_display = ('advertisement', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('advertisement__title', 'user__username', 'review')


# Register models
admin.site.register(User, CustomUserAdmin)
admin.site.register(Category)
admin.site.register(Advertisement, AdvertisementAdmin)
admin.site.register(RentRequest, RentRequestAdmin)
admin.site.register(Favorite, FavoriteAdmin)
admin.site.register(Rating, RatingAdmin)