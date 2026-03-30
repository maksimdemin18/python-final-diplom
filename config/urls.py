from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from accounts.views import ConfirmEmailView, LoginView, PasswordResetConfirmView, PasswordResetRequestView, ProfileViewSet, RegisterView
from catalog.views import CategoryViewSet, ProductViewSet
from config.api_views import ApiRootView, TaskStatusView
from orders.views import BasketViewSet, ContactViewSet, OrderViewSet
from partners.views import PartnerViewSet

router = DefaultRouter()
router.register('profile', ProfileViewSet, basename='profile')
router.register('categories', CategoryViewSet, basename='category')
router.register('products', ProductViewSet, basename='product')
router.register('contacts', ContactViewSet, basename='contact')
router.register('basket', BasketViewSet, basename='basket')
router.register('orders', OrderViewSet, basename='order')
router.register('partner', PartnerViewSet, basename='partner')

urlpatterns = [
    path('', ApiRootView.as_view(), name='api-root'),
    path('admin/', admin.site.urls),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/schema/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    path('api/v1/auth/register/', RegisterView.as_view(), name='register'),
    path('api/v1/auth/confirm-email/', ConfirmEmailView.as_view(), name='confirm-email'),
    path('api/v1/auth/login/', LoginView.as_view(), name='login'),
    path('api/v1/auth/password-reset/', PasswordResetRequestView.as_view(), name='password-reset'),
    path('api/v1/auth/password-reset/confirm/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    path('api/v1/tasks/<str:task_id>/', TaskStatusView.as_view(), name='task-status'),
    path('api/v1/', include(router.urls)),
]
