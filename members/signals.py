from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import ScriptRegistry


@receiver(post_save, sender=ScriptRegistry)
def parse_script_after_upload(
    sender,
    instance,
    created,
    **kwargs
):

    if not instance.script_file:
        return

    # ScriptCompiler 在 save 前会给 instance 插一个 _skip_parse 标记，
    # 防止自己触发的 save 又回来叫自己，形成无限递归。
    if getattr(instance, "_skip_parse", False):
        return

    instance.execute_script_parser()