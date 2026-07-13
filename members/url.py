from django.urls import path

from . import views

app_name = 'members'

urlpatterns = [
    path('api/profile/<slug>/', views.api_get_profile, name='api_get_profile'),
    path('api/oicq/friends/', views.get_oicq_friend_list, name='get_oicq_friend_list'),
    path('api/update_status/', views.api_update_status, name='api_update_status'),
    path('docs/syntax/', views.syntax_help, name='syntax_help'),
]