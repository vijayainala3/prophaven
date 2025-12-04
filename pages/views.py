from django.shortcuts import render, redirect, get_object_or_404
from listings.models import Listing 
from django.core.mail import EmailMessage, send_mail
from django.contrib import messages
from django.conf import settings
from django.contrib.auth.decorators import login_required
from .models import SellerRequest
from realtors.models import Realtor
from datetime import datetime
import razorpay 
from django.views.decorators.csrf import csrf_exempt

def index(request):
    listings = Listing.objects.order_by('-list_date').filter(is_published=True)[:3]
    context = {'listings': listings}
    return render(request, 'pages/index.html', context)

def about(request):
    realtors = Realtor.objects.order_by('-hire_date')
    mvp_realtors = Realtor.objects.all().filter(is_mvp=True)
    context = {
        'realtors': realtors,
        'mvp_realtors': mvp_realtors
    }
    return render(request, 'pages/about.html', context)

# --- 1. SELLER SUBMITS REQUEST ---
def seller_request(request):
    if request.method == 'POST':
        # Save form data
        req = SellerRequest(
            seller_name=request.POST['seller_name'],
            seller_contact=request.POST['seller_contact'],
            seller_email=request.POST['seller_email'],
            display_email=request.POST['display_email'],
            display_phone=request.POST['display_phone'],
            address=request.POST['address'],
            price=request.POST['price'],
            description=request.POST['description'],
            bedrooms=request.POST['bedrooms'],
            bathrooms=request.POST['bathrooms'],
            garage=request.POST['garage'],
            sqft=request.POST['sqft'],
            lot_size=request.POST['lot_size'],
            
            # Photos (4)
            photo_main=request.FILES.get('photo_main'),
            photo_1=request.FILES.get('photo_1'),
            photo_2=request.FILES.get('photo_2'),
            photo_3=request.FILES.get('photo_3'),
            
            # Videos (3)
            video=request.FILES.get('video'),
            video_2=request.FILES.get('video_2'),
            video_3=request.FILES.get('video_3'),
        )
        req.save()

        # Email Links
        domain = 'http://prophaven.pythonanywhere.com'
        approve_link = f"{domain}/pages/approve/{req.id}"
        reject_link = f"{domain}/pages/reject/{req.id}"

        subject = f"APPROVAL NEEDED: Property from {req.seller_name}"
        email_body = f"""
        New Property Request.
        Price: {req.price}
        
        [ CLICK TO APPROVE ]: {approve_link}
        [ CLICK TO REJECT ]: {reject_link}
        """

        email = EmailMessage(subject, email_body, settings.EMAIL_HOST_USER, ['vijayainala3@gmail.com'])
        
        # Attach ALL files (Photos & Videos) to email
        for f_name, f_file in request.FILES.items():
            email.attach(f_file.name, f_file.read(), f_file.content_type)
            
        email.send()

        messages.success(request, 'Request Sent! Check your email later for payment instructions.')
        return redirect('index')

    return render(request, 'pages/seller_request.html')


# --- 2. ADMIN APPROVES ---
@login_required
def approve_request(request, request_id):
    req = get_object_or_404(SellerRequest, id=request_id)
    
    domain = 'http://prophaven.pythonanywhere.com'
    payment_link = f"{domain}/pages/pay-now/{req.id}"

    try:
        send_mail(
            "Property Approved! Payment Required",
            f"Hi {req.seller_name}, your property is approved. Pay listing fee here:\n{payment_link}",
            settings.EMAIL_HOST_USER,
            [req.seller_email], 
            fail_silently=False
        )
        messages.success(request, f'Approval Email sent to {req.seller_email}.')
    except:
        messages.error(request, "Error sending email to seller.")

    return redirect('index')


# --- 3. PAYMENT PAGE ---
def payment_page(request, request_id):
    req = get_object_or_404(SellerRequest, id=request_id)
    
    client = razorpay.Client(auth=(settings.RAZOR_KEY_ID, settings.RAZOR_KEY_SECRET))
    payment = client.order.create({'amount': 2000, 'currency': 'INR', 'payment_capture': '1'})
    
    context = {'req': req, 'payment': payment, 'razor_key': settings.RAZOR_KEY_ID}
    return render(request, 'pages/payment.html', context)


# --- 4. VERIFY & PUBLISH ---
@csrf_exempt
def confirm_payment(request, request_id):
    if request.method == 'POST':
        req = get_object_or_404(SellerRequest, id=request_id)
        
        payment_id = request.POST.get('razorpay_payment_id')
        order_id = request.POST.get('razorpay_order_id')
        signature = request.POST.get('razorpay_signature')

        client = razorpay.Client(auth=(settings.RAZOR_KEY_ID, settings.RAZOR_KEY_SECRET))
        
        try:
            check = client.utility.verify_payment_signature({
                'razorpay_order_id': order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature
            })
            
            # Create Listing
            agent = Realtor.objects.first() 
            city_val = "Vijayawada"
            if "," in req.address: city_val = req.address.split(",")[-1].strip()

            new_listing = Listing(
                realtor=agent,
                title=f"Featured: {req.address}",
                address=req.address,
                city=city_val,
                state="AP",
                zipcode="520000",
                description=f"{req.description}\n\n[Razorpay Verified: {payment_id}]",
                price=req.price,
                bedrooms=req.bedrooms,
                bathrooms=req.bathrooms,
                garage=req.garage,
                sqft=req.sqft,
                lot_size=req.lot_size,
                
                # Map Photos
                photo_main=req.photo_main,
                photo_1=req.photo_1,
                photo_2=req.photo_2,
                photo_3=req.photo_3,
                
                # Map Videos (This is what we added!)
                video=req.video,
                video_2=req.video_2,
                video_3=req.video_3,
                
                is_published=True,
                list_date=datetime.now()
            )
            new_listing.save()

            # Notifications
            send_mail(
                f"💸 Payment Received: ₹20 from {req.seller_name}",
                f"Transaction ID: {payment_id}\nProperty: {req.address}\n\nThe listing is now LIVE.",
                settings.EMAIL_HOST_USER,
                ['vijayainala3@gmail.com'], 
                fail_silently=False
            )

            if req.seller_email:
                send_mail(
                    "✅ Payment Successful! Your Property is Live",
                    f"Hi {req.seller_name}, we received your payment. Your property is now live on PropHaven!",
                    settings.EMAIL_HOST_USER,
                    [req.seller_email],
                    fail_silently=False
                )

            req.delete()
            return render(request, 'pages/success.html')

        except Exception as e:
            print(e)
            messages.error(request, "Payment Verification Failed!")
            return redirect('index')

    return redirect('index')


# --- 5. REJECT ---
@login_required
def reject_request(request, request_id):
    req = get_object_or_404(SellerRequest, id=request_id)
    req.delete()
    messages.warning(request, 'Request Rejected.')
    return redirect('index')