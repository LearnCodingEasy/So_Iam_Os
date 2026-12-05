"""Private messaging + blocking: authorization, privacy, polling, notifications."""

from unittest import mock

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.db import connection
from rest_framework.test import APIClient

from notification.models import Notification
from social.models import Conversation, Friendship, FriendshipRequest, Follow, Message, SocialProfile, UserBlock
from social.services import blocking

User = get_user_model()
CONV = "/api/social/conversations/"


def client_for(user):
    c = APIClient()
    c.force_authenticate(user=user)
    return c


class Base(TestCase):
    def setUp(self):
        mk = lambda tag: User.objects.create_user(email=f"{tag}@example.test", password="safe-test-password", name=tag.title())
        self.a, self.b, self.c = mk("alice"), mk("bob"), mk("carol")
        self.ca, self.cb, self.cc = client_for(self.a), client_for(self.b), client_for(self.c)

    def open(self, client, other):
        res = client.post(CONV, {"user": str(other.pk)}, format="json")
        self.assertIn(res.status_code, (200, 201), res.data)
        return res.data["id"]

    def send(self, client, conv, text="hello"):
        return client.post(f"{CONV}{conv}/messages/", {"content": text}, format="json")


class ConversationTests(Base):
    def test_a_can_message_b_and_b_sees_it_unread(self):
        conv = self.open(self.ca, self.b)
        self.assertEqual(self.send(self.ca, conv, "Hi Bob").status_code, 201)
        listing = self.cb.get(CONV).data
        self.assertEqual(len(listing), 1)
        self.assertEqual(listing[0]["unread_count"], 1)
        self.assertEqual(listing[0]["other_user"]["full_name"], self.a.full_name)
        self.assertEqual(listing[0]["last_message"]["preview"], "Hi Bob")
        self.assertEqual(self.ca.get(CONV).data[0]["unread_count"], 0)  # own messages are never unread

    def test_response_does_not_expose_email_or_internal_fields(self):
        conv = self.open(self.ca, self.b)
        self.send(self.ca, conv)
        blob = str(self.cb.get(CONV).data) + str(self.cb.get(f"{CONV}{conv}/messages/").data)
        self.assertNotIn("example.test", blob)

    def test_one_conversation_per_pair_in_both_directions(self):
        first = self.ca.post(CONV, {"user": str(self.b.pk)}, format="json")
        again = self.ca.post(CONV, {"user": str(self.b.pk)}, format="json")
        reverse = self.cb.post(CONV, {"user": str(self.a.pk)}, format="json")
        self.assertEqual((first.status_code, again.status_code, reverse.status_code), (201, 200, 200))
        self.assertEqual({first.data["id"], again.data["id"], reverse.data["id"]}, {first.data["id"]})
        self.assertEqual(Conversation.objects.count(), 1)

    def test_db_constraint_blocks_duplicate_direct_key(self):
        key = "x:y"
        Conversation.objects.create(direct_key=key)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Conversation.objects.create(direct_key=key)

    def test_cannot_message_self_or_unknown_or_inactive(self):
        self.assertEqual(self.ca.post(CONV, {"user": str(self.a.pk)}, format="json").status_code, 404)
        self.assertEqual(self.ca.post(CONV, {"user": "00000000-0000-0000-0000-000000000000"}, format="json").status_code, 404)
        self.assertEqual(self.ca.post(CONV, {"user": "nope"}, format="json").status_code, 400)
        self.assertEqual(self.ca.post(CONV, {}, format="json").status_code, 400)
        self.c.is_active = False
        self.c.save()
        self.assertEqual(self.ca.post(CONV, {"user": str(self.c.pk)}, format="json").status_code, 404)

    def test_non_discoverable_users_only_reachable_by_friends_or_existing_threads(self):
        SocialProfile.objects.create(user=self.b, discoverable=False)
        self.assertEqual(self.ca.post(CONV, {"user": str(self.b.pk)}, format="json").status_code, 404)
        Friendship.objects.create(user1=self.a, user2=self.b)
        self.assertEqual(self.ca.post(CONV, {"user": str(self.b.pk)}, format="json").status_code, 201)

    def test_empty_conversations_are_not_listed(self):
        self.open(self.ca, self.b)
        self.assertEqual(self.ca.get(CONV).data, [])

    def test_list_is_ordered_by_latest_message(self):
        c1, c2 = self.open(self.ca, self.b), self.open(self.ca, self.c)
        self.send(self.ca, c1)
        self.send(self.ca, c2)
        self.assertEqual([x["id"] for x in self.ca.get(CONV).data], [c2, c1])
        self.send(self.ca, c1)
        self.assertEqual([x["id"] for x in self.ca.get(CONV).data], [c1, c2])


class AuthorizationTests(Base):
    def test_non_participant_cannot_read_write_or_mark_read(self):
        conv = self.open(self.ca, self.b)
        self.send(self.ca, conv, "secret")
        self.assertEqual(self.cc.get(CONV).data, [])
        self.assertEqual(self.cc.get(f"{CONV}{conv}/").status_code, 404)
        self.assertEqual(self.cc.get(f"{CONV}{conv}/messages/").status_code, 404)
        self.assertEqual(self.send(self.cc, conv, "intrude").status_code, 404)
        self.assertEqual(self.cc.post(f"{CONV}{conv}/read/", {}, format="json").status_code, 404)
        self.assertEqual(Message.objects.count(), 1)
        self.assertEqual(self.cb.get(CONV).data[0]["unread_count"], 1)  # untouched by C

    def test_malformed_conversation_id_is_404_not_500(self):
        self.assertEqual(self.ca.get(f"{CONV}not-a-uuid/").status_code, 404)

    def test_unauthenticated_access_is_rejected_everywhere(self):
        conv = self.open(self.ca, self.b)
        anon = APIClient()
        for method, url in [
            ("get", CONV), ("post", CONV), ("get", f"{CONV}{conv}/"), ("get", f"{CONV}{conv}/messages/"),
            ("post", f"{CONV}{conv}/messages/"), ("post", f"{CONV}{conv}/read/"),
            ("get", "/api/social/messages/unread-count/"), ("get", "/api/social/blocks/"), ("post", "/api/social/blocks/"),
        ]:
            self.assertEqual(getattr(anon, method)(url).status_code, 401, (method, url))


class BlockingTests(Base):
    def block(self, client, target):
        return client.post("/api/social/blocks/", {"user": str(target.pk)}, format="json")

    def test_blocked_users_cannot_start_or_continue_a_conversation_either_way(self):
        conv = self.open(self.ca, self.b)
        self.send(self.ca, conv, "before block")
        self.assertEqual(self.block(self.ca, self.b).status_code, 201)
        # existing thread: neither side may send
        self.assertEqual(self.send(self.ca, conv).status_code, 403)
        self.assertEqual(self.send(self.cb, conv).status_code, 403)
        # new conversation attempts: both directions blocked, and no new rows
        self.assertEqual(self.cb.post(CONV, {"user": str(self.a.pk)}, format="json").status_code, 403)
        self.assertEqual(self.ca.post(CONV, {"user": str(self.b.pk)}, format="json").status_code, 403)
        self.assertEqual(Message.objects.count(), 1)

    def test_unblock_restores_messaging(self):
        conv = self.open(self.ca, self.b)
        self.block(self.ca, self.b)
        self.assertEqual(self.ca.delete(f"/api/social/blocks/{self.b.pk}/").status_code, 204)
        self.assertEqual(self.send(self.cb, conv).status_code, 201)

    def test_only_the_blocker_can_unblock(self):
        self.block(self.ca, self.b)
        self.assertEqual(self.cb.delete(f"/api/social/blocks/{self.a.pk}/").status_code, 404)
        self.assertTrue(UserBlock.objects.filter(blocker=self.a, blocked=self.b).exists())

    def test_block_validation_and_idempotency(self):
        self.assertEqual(self.block(self.ca, self.a).status_code, 400)
        self.assertEqual(self.ca.post("/api/social/blocks/", {"user": "x"}, format="json").status_code, 400)
        self.assertEqual(self.ca.post("/api/social/blocks/", {"user": "00000000-0000-0000-0000-000000000000"}, format="json").status_code, 404)
        self.assertEqual(self.block(self.ca, self.b).status_code, 201)
        self.assertEqual(self.block(self.ca, self.b).status_code, 200)
        self.assertEqual(UserBlock.objects.count(), 1)

    def test_block_list_shows_only_my_blocks(self):
        self.block(self.ca, self.b)
        self.block(self.cb, self.c)
        names = [x["full_name"] for x in self.ca.get("/api/social/blocks/").data]
        self.assertEqual(names, [self.b.full_name])
        self.assertEqual(self.cc.get("/api/social/blocks/").data, [])  # being blocked is not revealed

    def test_blocking_severs_friendship_requests_and_follows(self):
        Friendship.objects.create(user1=self.b, user2=self.a)
        Follow.objects.create(follower=self.a, following=self.b)
        Follow.objects.create(follower=self.b, following=self.a)
        req = FriendshipRequest.objects.create(sender=self.b, receiver=self.a)
        self.block(self.ca, self.b)
        self.assertFalse(Friendship.objects.exists())
        self.assertFalse(Follow.objects.exists())
        req.refresh_from_db()
        self.assertEqual(req.status, FriendshipRequest.Status.CANCELLED)

    def test_blocked_user_cannot_send_friend_request(self):
        self.block(self.ca, self.b)
        for client, target in ((self.cb, self.a), (self.ca, self.b)):
            res = client.post(f"/api/social/friends/{target.pk}/request/")
            self.assertEqual(res.status_code, 403, res.data)
        self.assertFalse(FriendshipRequest.objects.exists())

    def test_blocking_service_helpers(self):
        self.assertEqual(blocking.blocked_user_ids(self.a), set())
        blocking.block_user(self.a, self.b)
        self.assertEqual(blocking.blocked_user_ids(self.a), {self.b.pk})
        self.assertEqual(blocking.blocked_user_ids(self.b), {self.a.pk})
        self.assertTrue(blocking.is_blocked_between(self.b, self.a))
        self.assertFalse(blocking.is_blocked_between(self.a, self.c))


class MessageTests(Base):
    def test_content_validation(self):
        conv = self.open(self.ca, self.b)
        for bad in ("", "   \n ", "x" * 4001):
            res = self.send(self.ca, conv, bad)
            self.assertEqual(res.status_code, 400, bad[:10])
            self.assertIn("content", res.data)
        self.assertEqual(self.ca.post(f"{CONV}{conv}/messages/", {}, format="json").status_code, 400)
        self.assertEqual(Message.objects.count(), 0)
        self.assertEqual(self.send(self.ca, conv, "x" * 4000).status_code, 201)

    def test_markup_is_stored_and_returned_as_plain_text(self):
        conv = self.open(self.ca, self.b)
        payload = "<script>alert(1)</script> مرحبا"
        res = self.send(self.ca, conv, payload)
        self.assertEqual(res.data["content"], payload)
        self.assertTrue(res.data["is_mine"])
        self.assertFalse(self.cb.get(f"{CONV}{conv}/messages/").data["results"][0]["is_mine"])

    def test_polling_after_returns_only_newer_messages(self):
        conv = self.open(self.ca, self.b)
        ids = [self.send(self.ca, conv, f"m{i}").data["id"] for i in range(3)]
        res = self.cb.get(f"{CONV}{conv}/messages/", {"after": ids[0]}).data
        self.assertEqual([m["content"] for m in res["results"]], ["m1", "m2"])
        self.assertEqual(self.cb.get(f"{CONV}{conv}/messages/", {"after": ids[2]}).data["results"], [])

    def test_paging_is_oldest_first_with_has_more(self):
        conv = self.open(self.ca, self.b)
        ids = [self.send(self.ca, conv, f"m{i}").data["id"] for i in range(5)]
        page = self.ca.get(f"{CONV}{conv}/messages/", {"limit": 2}).data
        self.assertEqual([m["content"] for m in page["results"]], ["m3", "m4"])
        self.assertTrue(page["has_more"])
        older = self.ca.get(f"{CONV}{conv}/messages/", {"limit": 10, "before": page["results"][0]["id"]}).data
        self.assertEqual([m["content"] for m in older["results"]], ["m0", "m1", "m2"])
        self.assertFalse(older["has_more"])
        self.assertEqual(self.ca.get(f"{CONV}{conv}/messages/", {"after": "x"}).status_code, 400)
        self.assertEqual(self.ca.get(f"{CONV}{conv}/messages/", {"before": "-1"}).status_code, 400)

    def test_read_state_and_unread_counter(self):
        conv = self.open(self.ca, self.b)
        for i in range(3):
            self.send(self.ca, conv, f"m{i}")
        self.assertEqual(self.cb.get("/api/social/messages/unread-count/").data, {"unread_messages": 3, "unread_conversations": 1})
        first = self.cb.get(f"{CONV}{conv}/messages/").data["results"][0]["id"]
        self.assertEqual(self.cb.post(f"{CONV}{conv}/read/", {"up_to": first}, format="json").data["last_read_message_id"], first)
        self.assertEqual(self.cb.get("/api/social/messages/unread-count/").data["unread_messages"], 2)
        self.cb.post(f"{CONV}{conv}/read/", {}, format="json")
        self.assertEqual(self.cb.get("/api/social/messages/unread-count/").data, {"unread_messages": 0, "unread_conversations": 0})
        self.cb.post(f"{CONV}{conv}/read/", {"up_to": 1}, format="json")  # never moves backwards
        self.assertEqual(self.cb.get("/api/social/messages/unread-count/").data["unread_messages"], 0)
        self.assertEqual(self.cb.post(f"{CONV}{conv}/read/", {"up_to": "x"}, format="json").status_code, 400)

    def test_unread_counts_are_per_user(self):
        conv = self.open(self.ca, self.b)
        self.send(self.ca, conv)
        self.assertEqual(self.ca.get("/api/social/messages/unread-count/").data["unread_messages"], 0)
        self.assertEqual(self.cc.get("/api/social/messages/unread-count/").data["unread_messages"], 0)

    def test_deleted_sender_keeps_history_for_the_other_side(self):
        conv = self.open(self.ca, self.b)
        self.send(self.ca, conv, "bye")
        self.a.delete()
        msg = self.cb.get(f"{CONV}{conv}/messages/").data["results"][0]
        self.assertEqual((msg["content"], msg["sender"]["full_name"]), ("bye", "Deleted user"))

    def test_list_query_count_does_not_grow_with_conversations(self):
        users = [User.objects.create_user(email=f"u{i}@example.test", password="x", name=f"U{i}") for i in range(6)]
        c0 = self.open(self.ca, users[0])
        self.send(self.ca, c0)
        with CaptureQueriesContext(connection) as one:
            self.ca.get(CONV)
        for u in users[1:]:
            self.send(self.ca, self.open(self.ca, u))
        with CaptureQueriesContext(connection) as many:
            res = self.ca.get(CONV)
        self.assertEqual(len(res.data), 6)
        self.assertEqual(len(many), len(one))


class NotificationTests(Base):
    def notes(self, user):
        return Notification.objects.filter(user=user, type=Notification.Type.SOCIAL)

    def test_recipient_gets_one_notification_per_unread_conversation_without_message_text(self):
        conv = self.open(self.ca, self.b)
        for text in ("one", "two", "three"):
            self.send(self.ca, conv, text)
        notes = self.notes(self.b)
        self.assertEqual(notes.count(), 1)
        note = notes.first()
        self.assertNotIn("three", note.message + str(note.metadata))
        self.assertEqual(note.metadata["conversation_id"], conv)
        self.assertEqual(self.notes(self.a).count(), 0)
        self.assertEqual(self.notes(self.c).count(), 0)

    def test_new_notification_after_the_previous_one_was_read(self):
        conv = self.open(self.ca, self.b)
        self.send(self.ca, conv)
        self.notes(self.b).first().mark_read()
        self.send(self.ca, conv)
        self.assertEqual(self.notes(self.b).count(), 2)

    def test_notification_failure_never_loses_the_message(self):
        conv = self.open(self.ca, self.b)
        with mock.patch("notification.models.NotificationService.create", side_effect=RuntimeError("boom")):
            self.assertEqual(self.send(self.ca, conv, "still saved").status_code, 201)
        self.assertEqual(Message.objects.get().content, "still saved")
