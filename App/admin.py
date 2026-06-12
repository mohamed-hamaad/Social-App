from django.contrib import admin

# Register your models here.
from .models import Post, Profile, Comment, Notification
admin.site.register(Post)
admin.site.register(Profile)
admin.site.register(Comment)
admin.site.register(Notification)