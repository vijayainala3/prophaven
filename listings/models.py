from django.contrib.auth.models import User
from django.db import models
from datetime import datetime
from realtors.models import Realtor

class Listing(models.Model):
    realtor = models.ForeignKey(Realtor, on_delete=models.DO_NOTHING)
    title = models.CharField(max_length=200)
    address = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    zipcode = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    price = models.IntegerField()
    bedrooms = models.IntegerField()
    bathrooms = models.DecimalField(max_digits=2, decimal_places=1)
    garage = models.IntegerField(default=0)
    sqft = models.IntegerField()
    lot_size = models.DecimalField(max_digits=5, decimal_places=1)
    
    # Photos (Ensuring all are here to prevent errors)
    photo_main = models.ImageField(upload_to='photos/%Y/%m/%d/')
    photo_1 = models.ImageField(upload_to='photos/%Y/%m/%d/', blank=True)
    photo_2 = models.ImageField(upload_to='photos/%Y/%m/%d/', blank=True)
    photo_3 = models.ImageField(upload_to='photos/%Y/%m/%d/', blank=True)
    photo_4 = models.ImageField(upload_to='photos/%Y/%m/%d/', blank=True)
    photo_5 = models.ImageField(upload_to='photos/%Y/%m/%d/', blank=True)
    photo_6 = models.ImageField(upload_to='photos/%Y/%m/%d/', blank=True)
    
    # Videos
    video = models.FileField(upload_to='videos/%Y/%m/%d/', blank=True)
    video_2 = models.FileField(upload_to='videos/%Y/%m/%d/', blank=True)
    video_3 = models.FileField(upload_to='videos/%Y/%m/%d/', blank=True)
    
    # --- NEW MAP FIELDS ---
    # Stores GPS Coordinates (Default: Vijayawada)
    lat = models.DecimalField(max_digits=9, decimal_places=6, default=16.5062)
    lon = models.DecimalField(max_digits=9, decimal_places=6, default=80.6480)
    
    is_published = models.BooleanField(default=True)
    list_date = models.DateTimeField(default=datetime.now, blank=True)
    
    # Favorites
    favorites = models.ManyToManyField(User, related_name='favorites', blank=True)

    def __str__(self):
        return self.title