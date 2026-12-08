from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("signup/<int:shift_id>/", views.signup_for_shift, name="signup_for_shift"),
    path("withdraw/<int:shift_id>/", views.withdraw_from_shift, name="withdraw_from_shift"),
    path("organizer/", views.organizer_dashboard, name="organizer_dashboard"),
    path("attendance/<int:signup_id>/", views.mark_attendance, name="mark_attendance"),
]
