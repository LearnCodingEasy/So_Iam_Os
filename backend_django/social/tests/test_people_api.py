"""API, service and isolation tests for the Social "people" MVP."""

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from social.models import SocialCategory, SocialPerson
from social.services import people as svc

User = get_user_model()
PEOPLE = "/api/social/people/"
CATS = "/api/social/categories/"


def make_client(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


class Base(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="owner@example.test", password="safe-test-password", name="Owner")
        self.other = User.objects.create_user(email="other@example.test", password="safe-test-password", name="Other")
        self.client = make_client(self.user)
        self.other_client = make_client(self.other)

    def person(self, user=None, **kw):
        kw.setdefault("name", "Sara")
        return SocialPerson.objects.create(user=user or self.user, **kw)

    def category(self, user=None, name="Mentors"):
        return SocialCategory.objects.create(user=user or self.user, name=name)

    def ids(self, response):
        return [p["name"] for p in response.data]


class CreateReadUpdateTests(Base):
    def test_create_persists_and_sets_owner(self):
        res = self.client.post(PEOPLE, {"name": "  Ahmed  Ali ", "platform": "linkedin",
                                         "profile_url": "HTTPS://LinkedIn.com/in/ahmed/", "industry": "Software",
                                         "tags": ["Django", "django", " API "], "notes": "met at conf"}, format="json")
        self.assertEqual(res.status_code, 201, res.data)
        row = SocialPerson.objects.get(pk=res.data["id"])
        self.assertEqual(row.user, self.user)
        self.assertEqual(row.name, "Ahmed  Ali")  # outer whitespace trimmed
        self.assertEqual(row.profile_url, "https://linkedin.com/in/ahmed")
        self.assertEqual(row.tags, ["Django", "API"])
        self.assertEqual(res.data["platform_display"], "LinkedIn")

    def test_only_name_is_required(self):
        res = self.client.post(PEOPLE, {"name": "Just A Name"}, format="json")
        self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual(res.data["tags"], [])
        self.assertIsNone(res.data["category"])

    def test_owner_cannot_be_spoofed(self):
        res = self.client.post(PEOPLE, {"name": "X", "user": self.other.pk}, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(SocialPerson.objects.get(pk=res.data["id"]).user, self.user)

    def test_persists_for_a_brand_new_client_session(self):
        created = self.client.post(PEOPLE, {"name": "Persisted"}, format="json").data
        fresh = make_client(User.objects.get(pk=self.user.pk))  # new "session"
        listing = fresh.get(PEOPLE)
        self.assertEqual([p["id"] for p in listing.data], [created["id"]])
        self.assertEqual(fresh.get(f"{PEOPLE}{created['id']}/").data["name"], "Persisted")

    def test_update_patch_and_put(self):
        p = self.person(name="Old")
        res = self.client.patch(f"{PEOPLE}{p.pk}/", {"name": "New", "industry": "AI"}, format="json")
        self.assertEqual(res.status_code, 200, res.data)
        p.refresh_from_db()
        self.assertEqual((p.name, p.industry), ("New", "AI"))
        res = self.client.put(f"{PEOPLE}{p.pk}/", {"name": "Put"}, format="json")
        self.assertEqual(res.status_code, 200)

    def test_requires_authentication(self):
        anon = APIClient()
        p = self.person()
        for method, url in [("get", PEOPLE), ("post", PEOPLE), ("get", f"{PEOPLE}{p.pk}/"),
                            ("get", f"{PEOPLE}facets/"), ("get", CATS), ("post", CATS),
                            ("post", f"{PEOPLE}{p.pk}/archive/")]:
            self.assertEqual(getattr(anon, method)(url).status_code, 401, (method, url))


class ValidationTests(Base):
    def post(self, **data):
        return self.client.post(PEOPLE, data, format="json")

    def test_missing_and_blank_name(self):
        self.assertEqual(self.post().status_code, 400)
        self.assertIn("name", self.post(name="   ").data)

    def test_bad_urls_rejected(self):
        for bad in ["javascript:alert(1)", "ftp://x.com/a", "not a url", "https://user:pw@site.com/a", "//x.com"]:
            res = self.post(name="X", profile_url=bad)
            self.assertEqual(res.status_code, 400, bad)
            self.assertIn("profile_url", res.data)
        self.assertEqual(SocialPerson.objects.count(), 0)

    def test_invalid_platform_and_tags(self):
        self.assertIn("platform", self.post(name="X", platform="myspace").data)
        self.assertIn("tags", self.post(name="X", tags=["a" * 41]).data)
        self.assertIn("tags", self.post(name="X", tags=[f"t{i}" for i in range(21)]).data)
        self.assertEqual(self.post(name="X", tags="notalist").status_code, 400)

    def test_field_length_limits(self):
        self.assertIn("name", self.post(name="n" * 151).data)
        self.assertIn("notes", self.post(name="X", notes="n" * 5001).data)

    def test_duplicate_url_rejected_even_when_formatted_differently(self):
        self.assertEqual(self.post(name="A", profile_url="https://x.com/a").status_code, 201)
        res = self.post(name="B", profile_url="https://X.com/a/")
        self.assertEqual(res.status_code, 400)
        self.assertIn("profile_url", res.data)

    def test_duplicate_url_allowed_for_other_user_and_after_archive(self):
        first = self.post(name="A", profile_url="https://x.com/a").data
        self.assertEqual(self.other_client.post(PEOPLE, {"name": "A", "profile_url": "https://x.com/a"}, format="json").status_code, 201)
        self.client.post(f"{PEOPLE}{first['id']}/archive/")
        self.assertEqual(self.post(name="A2", profile_url="https://x.com/a").status_code, 201)

    def test_restore_conflict_returns_409(self):
        first = self.post(name="A", profile_url="https://x.com/a").data
        self.client.post(f"{PEOPLE}{first['id']}/archive/")
        self.post(name="A2", profile_url="https://x.com/a")
        res = self.client.post(f"{PEOPLE}{first['id']}/restore/")
        self.assertEqual(res.status_code, 409)
        self.assertTrue(SocialPerson.objects.get(pk=first["id"]).is_archived)

    def test_db_constraint_blocks_duplicate_active_url(self):
        self.person(profile_url="https://x.com/a")
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.person(name="Dup", profile_url="https://x.com/a")


class ServiceTests(TestCase):
    def test_normalize_url(self):
        self.assertEqual(svc.normalize_url(""), "")
        self.assertEqual(svc.normalize_url(" https://Ex.com:8080/A/?q=1#frag "), "https://ex.com:8080/A?q=1")
        with self.assertRaises(svc.UrlError):
            svc.normalize_url("javascript:alert(1)")

    def test_normalize_tags_arabic_and_dedupe(self):
        self.assertEqual(svc.normalize_tags(["برمجة", " برمجة ", "Vue  3"]), ["برمجة", "Vue 3"])
        with self.assertRaises(ValueError):
            svc.normalize_tags([1])


class IsolationTests(Base):
    def test_list_only_returns_own(self):
        self.person(name="Mine")
        self.person(user=self.other, name="Theirs")
        self.assertEqual(self.ids(self.client.get(PEOPLE)), ["Mine"])
        self.assertEqual(self.ids(self.other_client.get(PEOPLE)), ["Theirs"])

    def test_foreign_person_is_404_for_every_action_and_unchanged(self):
        theirs = self.person(user=self.other, name="Theirs", archived_at=None)
        url = f"{PEOPLE}{theirs.pk}/"
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.patch(url, {"name": "Hacked"}, format="json").status_code, 404)
        self.assertEqual(self.client.put(url, {"name": "Hacked"}, format="json").status_code, 404)
        self.assertEqual(self.client.post(f"{url}archive/").status_code, 404)
        self.assertEqual(self.client.post(f"{url}restore/").status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)
        theirs.refresh_from_db()
        self.assertEqual(theirs.name, "Theirs")
        self.assertFalse(theirs.is_archived)

    def test_cannot_assign_foreign_or_unknown_category(self):
        theirs = self.category(user=self.other, name="Secret")
        p = self.person()
        for cid in (theirs.pk, 999999):
            res = self.client.patch(f"{PEOPLE}{p.pk}/", {"category": cid}, format="json")
            self.assertEqual(res.status_code, 400)
            self.assertIn("category", res.data)
        res = self.client.post(PEOPLE, {"name": "N", "category": theirs.pk}, format="json")
        self.assertEqual(res.status_code, 400)
        p.refresh_from_db()
        self.assertIsNone(p.category)

    def test_foreign_category_is_404_and_not_listed(self):
        theirs = self.category(user=self.other, name="Secret")
        self.assertEqual(self.client.get(CATS).data, [])
        self.assertEqual(self.client.patch(f"{CATS}{theirs.pk}/", {"name": "x"}, format="json").status_code, 404)
        self.assertEqual(self.client.post(f"{CATS}{theirs.pk}/archive/").status_code, 404)
        theirs.refresh_from_db()
        self.assertEqual(theirs.name, "Secret")
        self.assertFalse(theirs.is_archived)

    def test_facets_do_not_leak_other_users_values(self):
        self.person(user=self.other, name="T", industry="Secret Industry", tags=["secrettag"], platform="github")
        self.person(name="M", industry="Mine", tags=["mytag"], platform="linkedin")
        data = self.client.get(f"{PEOPLE}facets/").data
        self.assertEqual((data["industries"], data["tags"], data["platforms"], data["total"]),
                         (["Mine"], ["mytag"], ["linkedin"], 1))


class ArchiveDeleteTests(Base):
    def test_archive_hides_from_default_list_and_restore_returns(self):
        p = self.person()
        res = self.client.post(f"{PEOPLE}{p.pk}/archive/")
        self.assertTrue(res.data["is_archived"])
        self.assertEqual(self.client.get(PEOPLE).data, [])
        self.assertEqual(self.ids(self.client.get(PEOPLE, {"archived": "only"})), ["Sara"])
        self.assertEqual(self.ids(self.client.get(PEOPLE, {"archived": "include"})), ["Sara"])
        self.assertFalse(self.client.post(f"{PEOPLE}{p.pk}/restore/").data["is_archived"])
        self.assertEqual(self.ids(self.client.get(PEOPLE)), ["Sara"])

    def test_delete_requires_archive_first(self):
        p = self.person()
        res = self.client.delete(f"{PEOPLE}{p.pk}/")
        self.assertEqual(res.status_code, 409)
        self.assertTrue(SocialPerson.objects.filter(pk=p.pk).exists())
        self.client.post(f"{PEOPLE}{p.pk}/archive/")
        self.assertEqual(self.client.delete(f"{PEOPLE}{p.pk}/").status_code, 204)
        self.assertFalse(SocialPerson.objects.filter(pk=p.pk).exists())


class CategoryTests(Base):
    def test_create_rename_and_counts(self):
        res = self.client.post(CATS, {"name": "  Mentors "}, format="json")
        self.assertEqual(res.status_code, 201, res.data)
        cid = res.data["id"]
        self.assertEqual(res.data["name"], "Mentors")
        self.assertEqual(self.client.patch(f"{CATS}{cid}/", {"name": "Advisors"}, format="json").data["name"], "Advisors")
        self.assertEqual(self.client.get(CATS).data[0]["people_count"], 0)  # empty section

    def test_duplicate_names_case_insensitive_per_user(self):
        self.client.post(CATS, {"name": "Mentors"}, format="json")
        res = self.client.post(CATS, {"name": "mentors"}, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertIn("name", res.data)
        self.assertEqual(self.other_client.post(CATS, {"name": "Mentors"}, format="json").status_code, 201)

    def test_blank_name_rejected_and_delete_not_allowed(self):
        self.assertEqual(self.client.post(CATS, {"name": "  "}, format="json").status_code, 400)
        c = self.category()
        self.assertEqual(self.client.delete(f"{CATS}{c.pk}/").status_code, 405)

    def test_assign_move_and_persist(self):
        a, b = self.category(name="A"), self.category(name="B")
        p = self.person()
        self.client.patch(f"{PEOPLE}{p.pk}/", {"category": a.pk}, format="json")
        self.assertEqual(self.client.get(f"{PEOPLE}{p.pk}/").data["category_name"], "A")
        self.client.patch(f"{PEOPLE}{p.pk}/", {"category": b.pk}, format="json")
        p.refresh_from_db()
        self.assertEqual(p.category, b)
        counts = {c["name"]: c["people_count"] for c in self.client.get(CATS).data}
        self.assertEqual(counts, {"A": 0, "B": 1})
        self.client.patch(f"{PEOPLE}{p.pk}/", {"category": None}, format="json")
        p.refresh_from_db()
        self.assertIsNone(p.category)

    def test_archive_category_unassigns_people_and_frees_name(self):
        c = self.category(name="Temp")
        p1, p2 = self.person(name="One", category=c), self.person(name="Two", category=c, archived_at="2020-01-01T00:00:00Z")
        res = self.client.post(f"{CATS}{c.pk}/archive/")
        self.assertEqual(res.data["people_unassigned"], 2)
        for p in (p1, p2):
            p.refresh_from_db()
            self.assertIsNone(p.category)
        self.assertTrue(SocialPerson.objects.filter(pk=p1.pk).exists())
        self.assertEqual(self.client.get(CATS).data, [])
        self.assertEqual(len(self.client.get(CATS, {"archived": "include"}).data), 1)
        self.assertEqual(self.client.post(CATS, {"name": "Temp"}, format="json").status_code, 201)

    def test_cannot_assign_archived_category_or_rename_it(self):
        c = self.category()
        self.client.post(f"{CATS}{c.pk}/archive/")
        p = self.person()
        self.assertIn("category", self.client.patch(f"{PEOPLE}{p.pk}/", {"category": c.pk}, format="json").data)
        self.assertEqual(self.client.patch(f"{CATS}{c.pk}/", {"name": "New"}, format="json").status_code, 404)


class FilterTests(Base):
    def setUp(self):
        super().setUp()
        self.mentors, self.peers = self.category(name="Mentors"), self.category(name="Peers")
        self.a = self.person(name="Ahmed Hassan", platform="linkedin", industry="Software", tags=["Django", "Vue"],
                             notes="Great talk on APIs", profile_url="https://linkedin.com/in/ahmed", category=self.mentors)
        self.b = self.person(name="Mona Said", platform="youtube", industry="Education", tags=["برمجة"], category=self.peers)
        self.c = self.person(name="Karim", platform="linkedin", industry="software", tags=["vue"])
        self.gone = self.person(name="Archived Guy", industry="Software", archived_at="2020-01-01T00:00:00Z")
        self.person(user=self.other, name="Ahmed Other", industry="Software")

    def q(self, **params):
        return sorted(self.ids(self.client.get(PEOPLE, params)))

    def test_default_excludes_archived_and_other_users(self):
        self.assertEqual(self.q(), ["Ahmed Hassan", "Karim", "Mona Said"])

    def test_search_fields(self):
        self.assertEqual(self.q(search="ahm"), ["Ahmed Hassan"])
        self.assertEqual(self.q(search="education"), ["Mona Said"])      # industry
        self.assertEqual(self.q(search="talk on apis"), ["Ahmed Hassan"])  # notes
        self.assertEqual(self.q(search="linkedin.com/in"), ["Ahmed Hassan"])  # url
        self.assertEqual(self.q(search="peers"), ["Mona Said"])          # category name
        self.assertEqual(self.q(search="django"), ["Ahmed Hassan"])      # tag substring
        self.assertEqual(self.q(search="برمج"), ["Mona Said"])           # Arabic tag
        self.assertEqual(self.q(search="zzz"), [])

    def test_filters(self):
        self.assertEqual(self.q(platform="linkedin"), ["Ahmed Hassan", "Karim"])
        self.assertEqual(self.q(industry="SOFTWARE"), ["Ahmed Hassan", "Karim"])
        self.assertEqual(self.q(tag="VUE"), ["Ahmed Hassan", "Karim"])
        self.assertEqual(self.q(tag="برمجة"), ["Mona Said"])
        self.assertEqual(self.q(tag="vu"), [])  # tag filter is exact, search is substring
        self.assertEqual(self.q(category=self.mentors.pk), ["Ahmed Hassan"])
        self.assertEqual(self.q(category="none"), ["Karim"])
        self.assertEqual(self.q(category="abc"), [])

    def test_combined_filters_and_reset(self):
        self.assertEqual(self.q(platform="linkedin", tag="vue", category="none"), ["Karim"])
        self.assertEqual(self.q(platform="linkedin", search="karim", industry="software"), ["Karim"])
        self.assertEqual(self.q(platform="", search="", tag=""), ["Ahmed Hassan", "Karim", "Mona Said"])

    def test_archived_modes_and_ordering(self):
        self.assertEqual(self.q(archived="only"), ["Archived Guy"])
        self.assertEqual(len(self.q(archived="include")), 4)
        self.assertEqual(self.ids(self.client.get(PEOPLE, {"ordering": "-name"}))[0], "Mona Said")

    def test_facets_counts(self):
        data = self.client.get(f"{PEOPLE}facets/").data
        self.assertEqual((data["total"], data["uncategorized"], data["archived"]), (3, 1, 1))
        self.assertEqual(data["platforms"], ["linkedin", "youtube"])
        self.assertEqual(data["industries"], ["Education", "Software"])
        self.assertEqual(data["tags"], ["Django", "Vue", "برمجة"])


class RegressionTests(TestCase):
    def test_existing_registered_user_social_routes_still_resolve(self):
        self.assertEqual(reverse("my-social-profile"), "/api/social/profile/")
        self.assertEqual(reverse("recommendations"), "/api/social/recommendations/")
