from django.contrib import admin

from .models import User, Restaurant, Item, Cart

admin.site.register(User)
admin.site.register(Restaurant)
admin.site.register(Item)
admin.site.register(Cart)
