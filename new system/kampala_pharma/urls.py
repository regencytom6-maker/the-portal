"""
URL configuration for kampala_pharma project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from dashboards.views import dashboard_home
from dashboards import api_batch_views

urlpatterns = [
    path('', dashboard_home, name='home'),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('bmr/', include('bmr.urls', namespace='bmr')),
    path('dashboard/', include('dashboards.urls', namespace='dashboards')),
    path('reports/', include('reports.urls', namespace='reports')),
    path('fgs/', include('fgs_management.urls', namespace='fgs_management')),
    path('quality/defects/', include('defect_reports.urls')),
    path('raw-materials/', include('raw_materials.urls', namespace='raw_materials')),
    path('products/', include('products.urls', namespace='products')),
    
    # API endpoints for batch selection and dispensing
    path('api/bmr/<int:bmr_id>/materials/', api_batch_views.get_bmr_materials, name='api_get_bmr_materials'),
    path('api/raw-materials/<str:material_code>/available-batches/', api_batch_views.get_available_batches, name='api_get_available_batches'),
    path('api/raw-materials/dispensing/<int:bmr_id>/save-material/', api_batch_views.save_material_dispensing, name='api_save_material_dispensing'),
    path('api/raw-materials/dispensing/<int:bmr_id>/complete/', api_batch_views.complete_dispensing, name='api_complete_dispensing'),
    
    # API URLs will be added later
    # path('api/', include('bmr.urls')),
    # path('api/', include('workflow.urls')),
    # path('api/', include('dashboards.urls')),
    # path('api/', include('products.urls')),
]

# Serve media and static files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
