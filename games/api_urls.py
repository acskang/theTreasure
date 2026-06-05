from django.urls import path

from . import api_views

app_name = "games_api"

urlpatterns = [
    path("auth/login/", api_views.AuthLoginAPIView.as_view(), name="login"),
    path("games/", api_views.GameListAPIView.as_view(), name="game_list"),
    path("games/<int:game_id>/", api_views.GameDetailAPIView.as_view(), name="game_detail"),
    path("games/<int:game_id>/join/", api_views.JoinGameAPIView.as_view(), name="game_join"),
    path("games/<int:game_id>/my-participation/", api_views.MyParticipationAPIView.as_view(), name="my_participation"),
    path("games/<int:game_id>/hints/", api_views.HintListAPIView.as_view(), name="hint_list"),
    path("games/<int:game_id>/jigsaw-board/", api_views.JigsawBoardAPIView.as_view(), name="jigsaw_board"),
    path("games/<int:game_id>/hint-requests/", api_views.HintRequestCreateAPIView.as_view(), name="hint_request"),
    path("games/<int:game_id>/claims/", api_views.TreasureClaimCreateAPIView.as_view(), name="claim_create"),
    path("certificates/", api_views.CertificateListAPIView.as_view(), name="certificate_list"),
    path("games/<int:game_id>/audience/status/", api_views.AudienceStatusAPIView.as_view(), name="audience_status"),
    path("games/<int:game_id>/audience/events/", api_views.AudienceEventsAPIView.as_view(), name="audience_events"),
]
