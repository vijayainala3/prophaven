from django.contrib import admin
from .models import Contact

class ContactAdmin(admin.ModelAdmin):
    # Columns to show in the list
    list_display = ('id', 'name', 'listing', 'email', 'contact_date')
    # Clickable links
    list_display_links = ('id', 'name')
    # Search bar functionality
    search_fields = ('name', 'email', 'listing')
    # Pagination
    list_per_page = 25

admin.site.register(Contact, ContactAdmin)