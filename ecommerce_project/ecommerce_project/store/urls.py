from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('add/', views.product_add, name='product_add'),
    path('product/<slug:slug>/delete/', views.product_delete, name='product_delete'),
]