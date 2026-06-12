from django.urls import path
from django.contrib import admin
from django.conf.urls.static import static

from Social_app import settings

from .views import *

urlpatterns = [
    path('', home, name='home'),
    path('register/', register, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('profile/<str:username>/', profile, name='profile'),
    path('complete-profile/<str:username>/', complete_profile, name='complete_profile'),
    path('post/create/', create_post, name='create_post'),
    path('notifications/', notifications, name='notifications'),    
    path("like_post/<int:post_id>/", like_post, name="like_post"),
    path("comment_post/<int:post_id>/", comment_post, name="comment_post"),
    path('edit_post/<int:post_id>/', edit_post, name='edit_post'),
    path('delete_post/<int:post_id>/', delete_post, name='delete_post'),
    path('get_comments/<int:post_id>/', get_comments, name='get_comments'),
    path('reply_comment/<int:comment_id>/', reply_comment, name='reply_comment'),
    path('delete_comment/<int:comment_id>/', delete_comment, name='delete_comment'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

