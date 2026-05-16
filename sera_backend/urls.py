from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from admin_panel.admin_views import admin_dashboard_view

urlpatterns = [
    path('admin/', admin_dashboard_view, name='admin_dashboard'),
    path('admin/', admin.site.urls),
    path('api/auth/', include('users.urls')),
    path('api/users/', include('users.urls')),

    path('api/chat/', include('chat.urls')),
    path('api/moods/', include('moods.urls')),
    path('api/reports/', include('reports.urls')),
    path('api/recommendations/', include('recommendations.urls')),
    path('api/notifications/', include('notifications.urls')),
    path('api/accessibility/', include('users.urls_accessibility')),
    path('api/premium/', include('premium.urls')),
    path('api/admin/', include('admin_panel.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
