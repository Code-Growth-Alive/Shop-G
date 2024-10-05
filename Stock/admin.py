from django.contrib import admin
from .models import Piece, Category

admin.site.site_header = 'Shop-G Administration'
admin.site.site_title = 'Shop-G Admin'
admin.site.index_title = 'Shop-G Administration'


admin.site.register(Piece)
admin.site.register(Category)