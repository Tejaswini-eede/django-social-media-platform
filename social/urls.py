from django.urls import path
from . import views

urlpatterns = [
    path('home/', views.social_home, name='social_home'),
    path('auth/register/', views.register_user, name='register'),
    path('auth/login/', views.login_user, name='login'),
    path('auth/logout/', views.logout_user, name='logout'),
    path('posts/', views.manage_posts, name='posts'),
    path('posts/<int:post_id>/like/', views.like_post, name='like_post'),
    path('posts/<int:post_id>/comment/', views.add_comment, name='add_comment'),
    path('posts/<int:post_id>/share/', views.share_post, name='share_post'),
]