from django.urls import path

from . import manual_views


urlpatterns = [
    path("", manual_views.manual_home, name="manual-home"),
    path("view/<path:doc_path>/", manual_views.manual_view, name="manual-view"),
    path("raw/<path:doc_path>/", manual_views.manual_raw, name="manual-raw-view"),
]
