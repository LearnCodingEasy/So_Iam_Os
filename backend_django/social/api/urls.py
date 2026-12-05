# social/urls.py

from django.urls import path
from rest_framework.routers import SimpleRouter

from social.api import views as api


# People & sections (external contacts the user organises) — separate from registered-user friendships.
router = SimpleRouter()
router.register("people", api.SocialPersonViewSet, basename="social-person")
router.register("categories", api.SocialCategoryViewSet, basename="social-category")
router.register("conversations", api.ConversationViewSet, basename="social-conversation")

urlpatterns = [
    path("recommendations/", api.recommendations, name="recommendations"),
    path("profile/", api.my_profile, name="my-social-profile"),
    path("messages/unread-count/", api.unread_count, name="social-unread-count"),
    path("blocks/", api.blocks, name="social-blocks"),
    path("blocks/<uuid:pk>/", api.unblock, name="social-unblock"),


    # 💡 Suggestions
    path(
        "friends/suggested/",
        api.my_friendship_suggestions,
        name="my_friendship_suggestions",
    ),

    # 👥 Friends
    path(
        "friends/<uuid:pk>/",
        api.friends,
        name="friends",
    ),

    # 📤 Send request
    path(
        "friends/<uuid:pk>/request/",
        api.send_friendship_request,
        name="send_friendship_request",
    ),

    # 🤝 Accept / Reject / Cancel
    path(
        "friends/<uuid:pk>/<str:action>/",
        api.handle_request,
        name="handle_request",
    ),

    # ❌ Unfriend
    path(
        "friends/<uuid:pk>/unfriend/",
        api.unfriend,
        name="unfriend",
    ),
]

urlpatterns += router.urls
