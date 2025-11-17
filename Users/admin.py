from django.contrib import admin

from .users.models import Users

from .menues.models import Menues

# Register your models here.
admin.site.register(Menues)
admin.site.register(Users)