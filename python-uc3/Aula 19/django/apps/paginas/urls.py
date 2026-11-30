from django.urls import path
from .views import IndexView

app_name = "paginas"

urlpatterns = [
    path("", IndexView.as_view(), name="home"),
]