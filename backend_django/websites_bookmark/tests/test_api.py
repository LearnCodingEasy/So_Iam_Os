from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from websites_bookmark.models import BookmarkSite


class BookmarkAPITests(APITestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            email="bookmark-owner@example.com",
            password="test-password-123",
            name="Bookmark Owner",
        )
        self.list_url = reverse("websites_bookmark:list-create")

    def test_anonymous_user_sees_only_shared_bookmarks(self):
        shared = BookmarkSite.objects.create(
            title="Shared",
            url="/shared/",
            link_kind="module",
        )
        BookmarkSite.objects.create(
            title="Private",
            url="/private/",
            link_kind="module",
            user=self.user,
        )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item["id"] for item in response.data], [shared.id])

    def test_authenticated_user_sees_shared_and_owned_bookmarks(self):
        shared = BookmarkSite.objects.create(
            title="Shared",
            url="/shared/",
            link_kind="module",
        )
        owned = BookmarkSite.objects.create(
            title="Owned",
            url="https://example.com",
            link_kind="external",
            user=self.user,
        )

        self.client.force_authenticate(self.user)
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            {item["id"] for item in response.data},
            {shared.id, owned.id},
        )

    def test_authenticated_user_can_create_bookmark(self):
        self.client.force_authenticate(self.user)

        response = self.client.post(
            self.list_url,
            {
                "title": "Documentation",
                "url": "https://example.com/docs",
                "link_kind": "external",
                "metadata": {"category": "docs"},
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        bookmark = BookmarkSite.objects.get(id=response.data["id"])
        self.assertEqual(bookmark.user, self.user)
        self.assertEqual(bookmark.metadata, {"category": "docs"})

    def test_anonymous_user_cannot_create_bookmark(self):
        response = self.client.post(
            self.list_url,
            {
                "title": "Example",
                "url": "/example/",
                "link_kind": "module",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_rejects_invalid_external_url(self):
        self.client.force_authenticate(self.user)

        response = self.client.post(
            self.list_url,
            {
                "title": "Invalid",
                "url": "https://not-a-domain",
                "link_kind": "external",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_cannot_update_another_users_bookmark(self):
        other_user = get_user_model().objects.create_user(
            email="another-owner@example.com",
            password="test-password-456",
            name="Another Owner",
        )
        bookmark = BookmarkSite.objects.create(
            title="Private",
            url="/private/",
            link_kind="module",
            user=other_user,
        )
        self.client.force_authenticate(self.user)

        response = self.client.patch(
            reverse("websites_bookmark:detail", args=[bookmark.id]),
            {"title": "Changed"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_owner_can_update_metadata(self):
        bookmark = BookmarkSite.objects.create(
            title="Owned",
            url="/owned/",
            link_kind="module",
            user=self.user,
        )
        self.client.force_authenticate(self.user)

        response = self.client.patch(
            reverse("websites_bookmark:metadata", args=[bookmark.id]),
            {"metadata": {"section": "tools"}},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        bookmark.refresh_from_db()
        self.assertEqual(bookmark.metadata, {"section": "tools"})

    def test_owner_can_reorder_bookmarks(self):
        first = BookmarkSite.objects.create(
            title="First",
            url="/first/",
            link_kind="module",
            user=self.user,
            sort_order=0,
        )
        second = BookmarkSite.objects.create(
            title="Second",
            url="/second/",
            link_kind="module",
            user=self.user,
            sort_order=1,
        )
        self.client.force_authenticate(self.user)

        response = self.client.patch(
            reverse("websites_bookmark:reorder"),
            {"ordered_ids": [second.id, first.id]},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        first.refresh_from_db()
        second.refresh_from_db()
        self.assertEqual(second.sort_order, 0)
        self.assertEqual(first.sort_order, 1)
