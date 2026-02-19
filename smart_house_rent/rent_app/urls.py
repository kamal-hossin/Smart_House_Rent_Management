from django.urls import path
from . import views

urlpatterns = [
    # Home and general views
    path('', views.home, name='home'),
    
    # Authentication
    path('register/', views.register, name='register'),
    path('verify-email/<int:user_id>/', views.verify_email, name='verify_email'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # User profile and management
    path('profile/', views.profile, name='profile'),
    path('favorites/', views.favorites, name='favorites'),
    
    # Advertisement management
    path('create-advertisement/', views.create_advertisement, name='create_advertisement'),
    path('edit-advertisement/<int:ad_id>/', views.edit_advertisement, name='edit_advertisement'),
    path('delete-advertisement/<int:ad_id>/', views.delete_advertisement, name='delete_advertisement'),
    path('advertisement/<int:ad_id>/', views.advertisement_detail, name='advertisement_detail'),
    
    # Rent requests
    path('send-rent-request/<int:ad_id>/', views.send_rent_request, name='send_rent_request'),
    path('manage-requests/', views.manage_requests, name='manage_requests'),
    path('respond-request/<int:request_id>/<str:action>/', views.respond_to_request, name='respond_to_request'),
    
    # Favorites
    path('toggle-favorite/<int:ad_id>/', views.toggle_favorite, name='toggle_favorite'),
    
    # Ratings
    path('rate-advertisement/<int:ad_id>/', views.rate_advertisement, name='rate_advertisement'),
    
    # Admin views
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-manage-advertisements/', views.admin_manage_advertisements, name='admin_manage_advertisements'),
    path('admin-approve-advertisement/<int:ad_id>/', views.admin_approve_advertisement, name='admin_approve_advertisement'),
    path('admin-reject-advertisement/<int:ad_id>/', views.admin_reject_advertisement, name='admin_reject_advertisement'),
    path('admin-delete-advertisement/<int:ad_id>/', views.admin_delete_advertisement, name='admin_delete_advertisement'),
]