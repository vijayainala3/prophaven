from django.db import models
from datetime import datetime

class SellerRequest(models.Model):
    seller_name = models.CharField(max_length=200, default="Unknown")
    seller_contact = models.CharField(max_length=100, default="")
    
    # Email to send the payment link
    seller_email = models.CharField(max_length=100, default="") 

    # Locked Info
    display_email = models.CharField(max_length=100, default="vijayainala3@gmail.com")
    display_phone = models.CharField(max_length=100, default="8125423241")
    
    # Property Details
    address = models.CharField(max_length=200)
    price = models.IntegerField()
    description = models.TextField()
    bedrooms = models.IntegerField(default=2)
    bathrooms = models.IntegerField(default=1)
    garage = models.IntegerField(default=0)
    sqft = models.IntegerField(default=1000)
    lot_size = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    
    # Photos
    photo_main = models.ImageField(upload_to='photos/requests/%Y/%m/%d/')
    photo_1 = models.ImageField(upload_to='photos/requests/%Y/%m/%d/')
    photo_2 = models.ImageField(upload_to='photos/requests/%Y/%m/%d/')
    
    # --- NEW VIDEO FIELD ---
    # Using FileField because videos are files, not images
    video = models.FileField(upload_to='videos/requests/%Y/%m/%d/', blank=True) # Main Video
    video_2 = models.FileField(upload_to='videos/requests/%Y/%m/%d/', blank=True)
    video_3 = models.FileField(upload_to='videos/requests/%Y/%m/%d/', blank=True)

    request_date = models.DateTimeField(default=datetime.now, blank=True)

    def __str__(self):
        return self.address