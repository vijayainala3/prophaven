from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator 
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Listing
from realtors.models import Realtor
from datetime import datetime

def index(request):
    # 1. Fetch all published listings, ordered by newest first
    listings = Listing.objects.order_by('-list_date').filter(is_published=True)

    # 2. Pagination Logic (Show 6 listings per page)
    paginator = Paginator(listings, 6) 
    page = request.GET.get('page')
    paged_listings = paginator.get_page(page)

    context = {
        'listings': paged_listings
    }
    return render(request, 'listings/listings.html', context)

@login_required(login_url='login') 
def listing(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)

    # Check if User Liked this House (Wishlist)
    is_fav = False
    if listing.favorites.filter(id=request.user.id).exists():
        is_fav = True

    context = {
        'listing': listing,
        'is_fav': is_fav
    }
    return render(request, 'listings/listing.html', context)

def search(request):
    queryset_list = Listing.objects.order_by('-list_date')
    
    if 'keywords' in request.GET:
        keywords = request.GET['keywords']
        if keywords:
            queryset_list = queryset_list.filter(description__icontains=keywords)

    if 'city' in request.GET:
        city = request.GET['city']
        if city:
            queryset_list = queryset_list.filter(city__iexact=city)

    if 'price' in request.GET:
        price = request.GET['price']
        if price:
            queryset_list = queryset_list.filter(price__lte=price)

    context = {
        'listings': queryset_list,
        'values': request.GET 
    }
    return render(request, 'listings/search.html', context)

@login_required(login_url='login')
def create_listing(request):
    if not request.user.is_staff:
        messages.error(request, "Access Denied. Only Owners can add listings.")
        return redirect('index')

    if request.method == 'POST':
        realtor_id = request.POST['realtor']
        title = request.POST['title']
        address = request.POST['address']
        city = request.POST['city']
        state = request.POST['state']
        zipcode = request.POST['zipcode']
        description = request.POST['description']
        price = request.POST['price']
        bedrooms = request.POST['bedrooms']
        bathrooms = request.POST['bathrooms']
        garage = request.POST['garage']
        sqft = request.POST['sqft']
        lot_size = request.POST['lot_size']
        is_published = request.POST.get('is_published', False) 
        if is_published == 'on': is_published = True

        photo_main = request.FILES['photo_main']
        photo_1 = request.FILES.get('photo_1')
        photo_2 = request.FILES.get('photo_2')
        photo_3 = request.FILES.get('photo_3')
        
        realtor = get_object_or_404(Realtor, id=realtor_id)
        
        listing = Listing(
            realtor=realtor,
            title=title,
            address=address,
            city=city,
            state=state,
            zipcode=zipcode,
            description=description,
            price=price,
            bedrooms=bedrooms,
            bathrooms=bathrooms,
            garage=garage,
            sqft=sqft,
            lot_size=lot_size,
            is_published=is_published,
            photo_main=photo_main,
            photo_1=photo_1,
            photo_2=photo_2,
            photo_3=photo_3,
            list_date=datetime.now()
        )
        
        listing.save()
        messages.success(request, 'Property Published Successfully!')
        return redirect('dashboard')

    else:
        realtors = Realtor.objects.all()
        return render(request, 'listings/create.html', {'realtors': realtors})

# --- WISHLIST LOGIC ---
@login_required(login_url='login')
def favorite_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    if listing.favorites.filter(id=request.user.id).exists():
        listing.favorites.remove(request.user) 
        messages.warning(request, 'Removed from Favorites')
    else:
        listing.favorites.add(request.user)    
        messages.success(request, 'Added to Favorites')
    return redirect('listing', listing_id=listing_id)

# --- EDIT LISTING (With Map Support) ---
@login_required(login_url='login')
def edit_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)

    # Security Check
    if not request.user.is_staff:
        return redirect('index')

    if request.method == 'POST':
        listing.title = request.POST['title']
        listing.address = request.POST['address']
        listing.city = request.POST['city']
        listing.state = request.POST['state']
        listing.zipcode = request.POST['zipcode']
        listing.description = request.POST['description']
        listing.price = request.POST['price']
        listing.bedrooms = request.POST['bedrooms']
        listing.bathrooms = request.POST['bathrooms']
        listing.garage = request.POST['garage']
        listing.sqft = request.POST['sqft']
        listing.lot_size = request.POST['lot_size']
        
        # Map Coordinates Update
        listing.lat = request.POST['lat']
        listing.lon = request.POST['lon']

        is_published = request.POST.get('is_published', False) 
        if is_published == 'on': 
            listing.is_published = True
        else:
            listing.is_published = False

        # Update Images only if new ones are provided
        if 'photo_main' in request.FILES: listing.photo_main = request.FILES['photo_main']
        if 'photo_1' in request.FILES: listing.photo_1 = request.FILES['photo_1']
        if 'photo_2' in request.FILES: listing.photo_2 = request.FILES['photo_2']
        if 'photo_3' in request.FILES: listing.photo_3 = request.FILES['photo_3']
        
        # Update Video
        if 'video' in request.FILES: listing.video = request.FILES['video']
        
        listing.save()
        messages.success(request, 'Property Updated Successfully!')
        return redirect('dashboard')

    else:
        realtors = Realtor.objects.all()
        context = {
            'listing': listing,
            'realtors': realtors
        }
        return render(request, 'listings/edit.html', context)                                                                                   