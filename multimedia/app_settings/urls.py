from django.urls import path

from multimedia.app_settings import views

urlpatterns = [
    path('', views.signin_view, name='app-settings-signin'),
    path('logout/', views.logout_view, name='app-settings-logout'),
    path('general/', views.general_view, name='app-settings-general'),
    path('bible-translations/', views.bible_translations_view, name='app-settings-bible'),
    path('hymn-books/', views.hymn_books_view, name='app-settings-hymns'),
    path('activity-logs/', views.activity_logs_view, name='app-settings-activity'),
    path('security/', views.security_view, name='app-settings-security'),
    path('security/totp-qr/', views.totp_qr_view, name='app-settings-totp-qr'),
]
