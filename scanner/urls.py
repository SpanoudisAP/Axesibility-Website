from django.urls import path  
from django.contrib.auth import views as auth_views 
from . import views 

urlpatterns = [
    path("", views.home, name="home"), 

    path(
        "scans/<int:scan_id>/", 
        views.scan_results, 
        name="scan_results", 
    ),

    path(
        "register/",  
        views.register, 
        name="register",  
    ),

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="scanner/login.html",
            redirect_authenticated_user=True,
            next_page="home",
        ),
        name="login",
    ),

    path(
        "logout/",
        auth_views.LogoutView.as_view(
            next_page="home",
        ),
        name="logout",
    ),

    path(
        "history/",
        views.scan_history, 
        name="scan_history",
    ),

    path( 
        "scans/<int:scan_id>/download/",
        views.download_scan_pdf, 
        name="download_scan_pdf", 
    ),

    path(
        "scans/<int:scan_id>/compare/",
        views.scan_comparison,
        name="scan_comparison",
    ),
]