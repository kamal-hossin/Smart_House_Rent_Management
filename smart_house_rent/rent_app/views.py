from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count, Avg
from django.utils import timezone
from django.core.paginator import Paginator
from .models import User, Category, Advertisement, RentRequest, Favorite, Rating
from .forms import UserRegistrationForm, AdvertisementForm, RentRequestForm, RatingForm


def home(request):
    """Home page - show approved advertisements"""
    advertisements = Advertisement.objects.filter(status='approved').order_by('-created_at')
    
    # Filtering
    category_id = request.GET.get('category')
    location = request.GET.get('location')
    min_rent = request.GET.get('min_rent')
    max_rent = request.GET.get('max_rent')
    
    if category_id:
        advertisements = advertisements.filter(category_id=category_id)
    if location:
        advertisements = advertisements.filter(location__icontains=location)
    if min_rent:
        advertisements = advertisements.filter(rent_amount__gte=min_rent)
    if max_rent:
        advertisements = advertisements.filter(rent_amount__lte=max_rent)
    
    # Pagination
    paginator = Paginator(advertisements, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    categories = Category.objects.all()
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'current_category': category_id,
        'current_location': location,
        'current_min_rent': min_rent,
        'current_max_rent': max_rent,
    }
    return render(request, 'rent_app/home.html', context)


def register(request):
    """User registration"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False  # User needs email verification
            user.save()
            user.send_verification_email()
            messages.success(request, 'Registration successful! Please check your email to verify your account.')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'rent_app/register.html', {'form': form})


def verify_email(request, user_id):
    """Email verification"""
    try:
        user = User.objects.get(id=user_id)
        user.is_verified = True
        user.is_active = True
        user.save()
        messages.success(request, 'Email verified successfully! You can now login.')
    except User.DoesNotExist:
        messages.error(request, 'Invalid verification link.')
    return redirect('login')


def user_login(request):
    """User login"""
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.is_active:
                login(request, user)
                return redirect('home')
            else:
                messages.error(request, 'Your account is not verified. Please check your email.')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'rent_app/login.html')


def user_logout(request):
    """User logout"""
    logout(request)
    return redirect('home')


@login_required
def profile(request):
    """User profile"""
    user = request.user
    my_advertisements = Advertisement.objects.filter(owner=user)
    my_requests = RentRequest.objects.filter(requester=user)
    favorites = Favorite.objects.filter(user=user)
    
    context = {
        'user': user,
        'my_advertisements': my_advertisements,
        'my_requests': my_requests,
        'favorites': favorites,
    }
    return render(request, 'rent_app/profile.html', context)


@login_required
def create_advertisement(request):
    """Create new advertisement"""
    if request.method == 'POST':
        form = AdvertisementForm(request.POST, request.FILES)
        if form.is_valid():
            advertisement = form.save(commit=False)
            advertisement.owner = request.user
            advertisement.save()
            messages.success(request, 'Advertisement created successfully! It will be reviewed by admin.')
            return redirect('profile')
    else:
        form = AdvertisementForm()
    return render(request, 'rent_app/create_advertisement.html', {'form': form})


@login_required
def edit_advertisement(request, ad_id):
    """Edit advertisement"""
    advertisement = get_object_or_404(Advertisement, id=ad_id, owner=request.user)
    
    if request.method == 'POST':
        form = AdvertisementForm(request.POST, request.FILES, instance=advertisement)
        if form.is_valid():
            form.save()
            messages.success(request, 'Advertisement updated successfully!')
            return redirect('profile')
    else:
        form = AdvertisementForm(instance=advertisement)
    return render(request, 'rent_app/edit_advertisement.html', {'form': form, 'advertisement': advertisement})


@login_required
def delete_advertisement(request, ad_id):
    """Delete advertisement"""
    advertisement = get_object_or_404(Advertisement, id=ad_id, owner=request.user)
    advertisement.delete()
    messages.success(request, 'Advertisement deleted successfully!')
    return redirect('profile')


@login_required
def advertisement_detail(request, ad_id):
    """View advertisement details"""
    advertisement = get_object_or_404(Advertisement, id=ad_id)
    ratings = advertisement.ratings.all()
    average_rating = advertisement.average_rating
    
    # Check if user has favorited this ad
    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, advertisement=advertisement).exists()
    
    # Check if user has already sent a rent request
    has_requested = False
    if request.user.is_authenticated:
        has_requested = RentRequest.objects.filter(
            advertisement=advertisement, 
            requester=request.user
        ).exists()
    
    # Check if advertisement is rented
    is_rented = advertisement.status == 'rented'
    
    context = {
        'advertisement': advertisement,
        'ratings': ratings,
        'average_rating': average_rating,
        'is_favorite': is_favorite,
        'has_requested': has_requested,
        'is_rented': is_rented,
    }
    return render(request, 'rent_app/advertisement_detail.html', context)


@login_required
def send_rent_request(request, ad_id):
    """Send rent request"""
    advertisement = get_object_or_404(Advertisement, id=ad_id)
    
    # Check if advertisement is already rented
    if advertisement.status == 'rented':
        messages.error(request, 'This advertisement is no longer available.')
        return redirect('advertisement_detail', ad_id=ad_id)
    
    # Check if user already sent a request
    existing_request = RentRequest.objects.filter(
        advertisement=advertisement, 
        requester=request.user
    ).first()
    
    if existing_request:
        messages.info(request, 'You have already sent a rent request for this advertisement.')
    else:
        if request.method == 'POST':
            form = RentRequestForm(request.POST)
            if form.is_valid():
                rent_request = form.save(commit=False)
                rent_request.advertisement = advertisement
                rent_request.requester = request.user
                rent_request.save()
                messages.success(request, 'Rent request sent successfully!')
        else:
            form = RentRequestForm()
        
        context = {
            'form': form,
            'advertisement': advertisement,
        }
        return render(request, 'rent_app/send_rent_request.html', context)
    
    return redirect('advertisement_detail', ad_id=ad_id)


@login_required
def manage_requests(request):
    """Manage rent requests (for advertisement owners)"""
    # Get all requests for advertisements owned by the current user
    advertisements = Advertisement.objects.filter(owner=request.user)
    requests = RentRequest.objects.filter(advertisement__in=advertisements).order_by('-created_at')
    
    context = {
        'requests': requests,
    }
    return render(request, 'rent_app/manage_requests.html', context)


@login_required
def respond_to_request(request, request_id, action):
    """Accept or reject rent request"""
    rent_request = get_object_or_404(RentRequest, id=request_id)
    
    # Check if user is the owner of the advertisement
    if rent_request.advertisement.owner != request.user:
        messages.error(request, 'You are not authorized to perform this action.')
        return redirect('manage_requests')
    
    # Check if advertisement is already rented
    if rent_request.advertisement.status == 'rented':
        messages.error(request, 'This advertisement is already rented.')
        return redirect('manage_requests')
    
    if action == 'accept':
        rent_request.accept()
        messages.success(request, 'Rent request accepted successfully!')
    elif action == 'reject':
        rent_request.reject()
        messages.success(request, 'Rent request rejected.')
    
    return redirect('manage_requests')


@login_required
def toggle_favorite(request, ad_id):
    """Add or remove advertisement from favorites"""
    advertisement = get_object_or_404(Advertisement, id=ad_id)
    
    favorite, created = Favorite.objects.get_or_create(
        user=request.user,
        advertisement=advertisement
    )
    
    if not created:
        # If favorite already exists, remove it
        favorite.delete()
        messages.success(request, 'Removed from favorites.')
    else:
        messages.success(request, 'Added to favorites.')
    
    return redirect('advertisement_detail', ad_id=ad_id)


@login_required
def favorites(request):
    """View user's favorite advertisements"""
    favorites = Favorite.objects.filter(user=request.user).select_related('advertisement')
    return render(request, 'rent_app/favorites.html', {'favorites': favorites})


@login_required
def rate_advertisement(request, ad_id):
    """Rate advertisement"""
    advertisement = get_object_or_404(Advertisement, id=ad_id)
    
    # Check if user has already rated this advertisement
    existing_rating = Rating.objects.filter(advertisement=advertisement, user=request.user).first()
    
    if existing_rating:
        messages.info(request, 'You have already rated this advertisement.')
        return redirect('advertisement_detail', ad_id=ad_id)
    
    if request.method == 'POST':
        form = RatingForm(request.POST)
        if form.is_valid():
            rating = form.save(commit=False)
            rating.advertisement = advertisement
            rating.user = request.user
            rating.save()
            messages.success(request, 'Thank you for your rating!')
            return redirect('advertisement_detail', ad_id=ad_id)
    else:
        form = RatingForm()
    
    context = {
        'form': form,
        'advertisement': advertisement,
    }
    return render(request, 'rent_app/rate_advertisement.html', context)


@login_required
def admin_dashboard(request):
    """Admin dashboard"""
    if request.user.role != 'admin':
        messages.error(request, 'Access denied. Admin only.')
        return redirect('home')
    
    # Statistics
    total_users = User.objects.count()
    total_advertisements = Advertisement.objects.count()
    pending_advertisements = Advertisement.objects.filter(status='pending').count()
    approved_advertisements = Advertisement.objects.filter(status='approved').count()
    rented_advertisements = Advertisement.objects.filter(status='rented').count()
    
    # Recent activities
    recent_advertisements = Advertisement.objects.order_by('-created_at')[:5]
    recent_requests = RentRequest.objects.order_by('-created_at')[:5]
    
    # Monthly statistics
    current_month = timezone.now().month
    current_year = timezone.now().year
    
    monthly_stats = Advertisement.objects.filter(
        created_at__year=current_year,
        created_at__month=current_month
    ).aggregate(
        total=Count('id'),
        approved=Count('id', filter=Q(status='approved')),
        pending=Count('id', filter=Q(status='pending'))
    )
    
    context = {
        'total_users': total_users,
        'total_advertisements': total_advertisements,
        'pending_advertisements': pending_advertisements,
        'approved_advertisements': approved_advertisements,
        'rented_advertisements': rented_advertisements,
        'recent_advertisements': recent_advertisements,
        'recent_requests': recent_requests,
        'monthly_stats': monthly_stats,
    }
    return render(request, 'rent_app/admin_dashboard.html', context)


@login_required
def admin_manage_advertisements(request):
    """Admin manage advertisements"""
    if request.user.role != 'admin':
        messages.error(request, 'Access denied. Admin only.')
        return redirect('home')
    
    advertisements = Advertisement.objects.all().order_by('-created_at')
    return render(request, 'rent_app/admin_manage_advertisements.html', {'advertisements': advertisements})


@login_required
def admin_approve_advertisement(request, ad_id):
    """Admin approve advertisement"""
    if request.user.role != 'admin':
        messages.error(request, 'Access denied. Admin only.')
        return redirect('home')
    
    advertisement = get_object_or_404(Advertisement, id=ad_id)
    advertisement.approve()
    messages.success(request, 'Advertisement approved successfully!')
    return redirect('admin_manage_advertisements')


@login_required
def admin_reject_advertisement(request, ad_id):
    """Admin reject advertisement"""
    if request.user.role != 'admin':
        messages.error(request, 'Access denied. Admin only.')
        return redirect('home')
    
    advertisement = get_object_or_404(Advertisement, id=ad_id)
    advertisement.reject()
    messages.success(request, 'Advertisement rejected.')
    return redirect('admin_manage_advertisements')


@login_required
def admin_delete_advertisement(request, ad_id):
    """Admin delete advertisement"""
    if request.user.role != 'admin':
        messages.error(request, 'Access denied. Admin only.')
        return redirect('home')
    
    advertisement = get_object_or_404(Advertisement, id=ad_id)
    advertisement.delete()
    messages.success(request, 'Advertisement deleted successfully!')
    return redirect('admin_manage_advertisements')