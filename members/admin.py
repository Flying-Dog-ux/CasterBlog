from django.contrib import admin

from .models import (
    CharacterProfile,
    UserCharacterProgress,
    ChatMessage,
    ScriptRegistry,
)


@admin.register(CharacterProfile)
class CharacterProfileAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "slug",
        "identity",
        "is_secret_character",
        "baseline_mood_text",
        "player_count",
    )

    search_fields = (
        "name",
        "slug",
        "identity",
    )

    list_filter = (
        "is_secret_character",
    )

    ordering = (
        "name",
    )

    def player_count(self, obj):
        return obj.user_progresses.count()

    player_count.short_description = "解锁人数"

@admin.register(ScriptRegistry)
class ScriptRegistryAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "name",
        "is_parsed_successfully",
        "uploaded_at",
    )

    search_fields = (
        "name",
    )

    readonly_fields = (
        "is_parsed_successfully",
        "parsed_log",
        "uploaded_at",
    )

    ordering = (
        "-uploaded_at",
    )

    fieldsets = (
        (
            "剧本信息",
            {
                "fields": (
                    "name",
                    "script_file",
                ),
                "description": (
                    '上传前请阅读 <a href="/members/docs/syntax/" '
                    'target="_blank">剧本语法规范</a>'
                ),
            },
        ),
        (
            "解析状态",
            {
                "fields": (
                    "is_parsed_successfully",
                    "parsed_log",
                    "uploaded_at",
                )
            },
        ),
    )

@admin.register(UserCharacterProgress)
class UserCharacterProgressAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "character",
        "is_unlocked",
        "current_script_node",
        "favorability_clout",
        "message_count",
        "last_interaction_time",
    )

    search_fields = (
        "user__username",
        "character__name",
        "current_script_node",
    )

    list_filter = (
        "is_unlocked",
        "character",
    )

    ordering = (
        "-last_interaction_time",
    )

    readonly_fields = (
        "unlocked_at",
        "last_interaction_time",
    )

    def message_count(self, obj):
        return obj.messages.count()

    message_count.short_description = "消息数"

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "progress",
        "sender_type",
        "short_content",
        "virtual_delivery_time",
        "delay_ms",
    )

    search_fields = (
        "content",
        "progress__user__username",
        "progress__character__name",
    )

    list_filter = (
        "sender_type",
        "virtual_delivery_time",
    )

    ordering = (
        "-virtual_delivery_time",
    )

    readonly_fields = (
        "progress",
        "sender_type",
        "content",
        "virtual_delivery_time",
        "delay_ms",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def short_content(self, obj):
        return obj.content[:50]

    short_content.short_description = "内容"