from django.urls import path
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views 

routers = DefaultRouter()
routers.register('categories', views.CategoryViewSet, basename='category')
routers.register('listings', views.ListingViewSet, basename='listing')

urlpatterns = [
    path('home', views.home, name='api_home'),
    path('articles/', views.listings, name='api_listings'),
    path('admin/', views.manager, name='auth'),
    path('login/', obtain_auth_token, name='api_token_auth'),  # new
    path('login-jwt/', TokenObtainPairView.as_view(), name='api_token_jwt'),  # new
    path('login-jwt-refresh/', TokenRefreshView.as_view(), name='api_token_jwt_refres'),  # new
    path('limited/', views.limited, name='limited'),
]

urlpatterns += routers.urls