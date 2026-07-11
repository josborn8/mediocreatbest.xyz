"""URL configuration for mabxyz_grd app."""

from __future__ import annotations

from django.urls import path

from . import views

app_name = 'mabxyz_grd'

urlpatterns = [
    path('', views.PostListView.as_view(), name='post_list'),
    path('posts/<slug:slug>/', views.post_detail, name='post_detail'),
]
