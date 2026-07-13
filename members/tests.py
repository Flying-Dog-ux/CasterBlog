from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from .models import CharacterProfile


class ApiUpdateStatusTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="admin", password="123456", is_staff=True)
        self.character = CharacterProfile.objects.create(
            slug="amiya",
            name="阿米娅",
            identity="管理员",
            baseline_mood_text="在线",
            personal_log_template="测试日志"
        )

    def test_admin_can_update_character_status_via_post(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("members:api_update_status"),
            {"slug": self.character.slug, "status_text": "维护中"},
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 200)
        self.character.refresh_from_db()
        self.assertEqual(self.character.baseline_mood_text, "维护中")


class ModalApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="viewer", password="123456")
        self.character = CharacterProfile.objects.create(
            slug="amiya",
            name="阿米娅",
            identity="管理员",
            baseline_mood_text="在线",
            personal_log_template="测试日志"
        )

    def test_profile_api_is_available_under_members_prefix(self):
        self.client.force_login(self.user)
        response = self.client.get(f"/members/api/profile/{self.character.slug}/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["name"], self.character.name)

    def test_friend_list_api_is_available_under_members_prefix(self):
        self.client.force_login(self.user)
        response = self.client.get("/members/api/oicq/friends/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "success")
