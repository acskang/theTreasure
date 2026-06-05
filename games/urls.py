from django.urls import path

from . import views

app_name = "games"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("games/", views.game_list, name="game_list"),
    path("treasure-images/", views.treasure_image_list, name="treasure_image_list"),
    path("treasure-images/create/", views.treasure_image_create, name="treasure_image_create"),
    path("treasure-images/<int:image_id>/", views.treasure_image_detail, name="treasure_image_detail"),
    path("treasure-images/<int:image_id>/edit/", views.treasure_image_update, name="treasure_image_update"),
    path("treasure-images/<int:image_id>/delete/", views.treasure_image_delete, name="treasure_image_delete"),
    path("games/create/", views.game_create, name="game_create"),
    path("games/<int:game_id>/", views.game_detail, name="game_detail"),
    path("games/<int:game_id>/announce/", views.game_announce, name="game_announce"),
    path("games/<int:game_id>/start/", views.game_start, name="game_start"),
    path("participations/<int:participation_id>/approve/", views.participation_approve, name="participation_approve"),
    path("participations/<int:participation_id>/reject/", views.participation_reject, name="participation_reject"),
    path(
        "participations/<int:participation_id>/unlock-map-pieces/",
        views.participation_unlock_map_pieces,
        name="participation_unlock_map_pieces",
    ),
    path("games/<int:game_id>/hints/create-first/", views.first_hint_create, name="first_hint_create"),
    path("jigsaw-hints/", views.jigsaw_hint_list, name="jigsaw_hint_list"),
    path("jigsaw-hints/create/", views.jigsaw_hint_create, name="jigsaw_hint_create"),
    path("jigsaw-hints/<int:template_id>/", views.jigsaw_hint_detail, name="jigsaw_hint_detail"),
    path("jigsaw-hints/<int:template_id>/generate/", views.jigsaw_hint_generate, name="jigsaw_hint_generate"),
    path(
        "jigsaw-hints/<int:template_id>/select-piece/<int:piece_id>/",
        views.jigsaw_hint_select_piece,
        name="jigsaw_hint_select_piece",
    ),
    path("jigsaw-hints/<int:template_id>/confirm/", views.jigsaw_hint_confirm, name="jigsaw_hint_confirm"),
    path("jigsaw-hints/<int:template_id>/archive/", views.jigsaw_hint_archive, name="jigsaw_hint_archive"),
    path("jigsaw-hints/<int:template_id>/delete/", views.jigsaw_hint_delete, name="jigsaw_hint_delete"),
    path("hint-requests/<int:hint_request_id>/respond/", views.hint_request_respond, name="hint_request_respond"),
    path("claims/<int:claim_id>/approve/", views.claim_approve, name="claim_approve"),
    path("claims/<int:claim_id>/reject/", views.claim_reject, name="claim_reject"),
    path("certificates/", views.certificate_list, name="certificate_list"),
    path("certificates/<int:certificate_id>/redeem/", views.certificate_redeem, name="certificate_redeem"),
    path("games/<int:game_id>/complete/", views.game_complete, name="game_complete"),
    path("games/<int:game_id>/cancel/", views.game_cancel, name="game_cancel"),
]
