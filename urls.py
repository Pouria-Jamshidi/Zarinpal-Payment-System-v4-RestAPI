from django.urls import path
from sales.views import send_request, verify

urlpatterns = [
    # ZarinPal payment
    path("request/", send_request, name="send_request"),
    path('verify/', verify , name='verify'),
]