from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('pets/', views.pet_list, name='pet_list'),
    path('pets/<int:pk>/', views.pet_detail, name='pet_detail'),
    path('adopt/', views.adopt_pet, name='adopt_general'),
    path('adopt/<int:pet_id>/', views.adopt_pet, name='adopt_pet'),
    path('donate/', views.donate, name='donate'),
    path('blog/', views.blog_list, name='blog_list'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),
]
