from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import os

class CharacterProfile(models.Model):
    """
    【对应角色注册+状态更新】
    存储角色的公共静态元数据。由系统管理员/后台初始化，所有用户访问的都是同一套底档。
    """
    slug = models.CharField(max_length=50, unique=True, help_text="唯一英文路由标识，如 'amiya', 'cyainos'")
    name = models.CharField(max_length=100, help_text="角色对外显示的昵称")
    identity = models.CharField(max_length=100, help_text="身份/备注，如 'ADMIN / 核心系统'")
    avatar_url = models.CharField(max_length=255, blank=True, null=True, help_text="头像静态路径")
    
    # 状态更新要素（角色处于什么固定文本或实时状态）
    baseline_mood_text = models.CharField(max_length=255, default="在线", help_text="默认个性签名或运行状态")
    personal_log_template = models.TextField(help_text="右侧面板展示的‘个人日志（状态的详情）’的基础文本")
    
    # 隐藏控制
    is_secret_character = models.BooleanField(default=False, help_text="是否为隐藏角色（未解锁前连列表都不显示）")

    def __str__(self):
        return self.name

    
class ScriptRegistry(models.Model):
    """
    【剧本自动化控制中心】
    在 Admin 上传原始文本剧本，后端自动解析并固化逻辑
    """
    name = models.CharField(max_length=100, help_text="剧本剧情名称，如 '阿米娅第一章'")
    # 指定存放在 media/raw_scripts/ 文件夹下
    script_file = models.FileField(
        upload_to='raw_scripts/', 
        help_text="请上传符合规范的文本剧本(.txt)"
    )

    compiled_json = models.JSONField(
        null=True,
        blank=True
    )

    is_parsed_successfully = models.BooleanField(default=False, help_text="系统是否解析成功")
    parsed_log = models.TextField(blank=True, null=True, help_text="解析日志或错误堆栈")
    uploaded_at = models.DateTimeField(auto_now_add=True)


    def execute_script_parser(self):
        '''解析文本文件'''

        from .services.script_service import ScriptCompiler

        ScriptCompiler.compile(self)

class UserCharacterProgress(models.Model):
    """
    【对应用户信息留根+解锁机制】
    核心关联表。只要这里有记录，说明该 User 触碰或解锁了该 Character。
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="unlocked_characters")
    character = models.ForeignKey(CharacterProfile, on_delete=models.CASCADE, related_name="user_progresses")
    
    # 🔓 解锁状态控制核心
    is_unlocked = models.BooleanField(default=False, help_text="用户是否真正解锁了该角色")
    unlocked_at = models.DateTimeField(null=True, blank=True, help_text="解锁时间点")
    
    # 剧本/会话树状态机接口（对应剧本注册的特殊条件）
    current_script_node = models.CharField(max_length=100, default="START", help_text="当前剧情/对话跑到了哪一个分支节点")
    favorability_clout = models.IntegerField(default=0, help_text="好感度/系统同步率权重，用来作为触发特殊对话的判定标准")
    
    # 链路追踪锚点
    last_interaction_time = models.DateTimeField(default=timezone.now, help_text="最后一次物理交互的时间，用来计算挂机嘴炮算法")

    
    runtime_state = models.JSONField(
        default=dict
    )

    class Meta:
        unique_together = ('user', 'character')

    def __str__(self):
        return f"{self.user.username} - {self.character.name} (Unlocked: {self.is_unlocked})"

class ChatMessage(models.Model):
    """
    【对应聊天内容留根】
    信息持久化。用来记录“用户跟这个角色具体聊了什么”，包含时间链推算元数据。
    """
    SENDER_TYPES = [('user', 'ME'), ('bot', 'PARTNER')]
    
    progress = models.ForeignKey(UserCharacterProgress, on_delete=models.CASCADE, related_name="messages")
    sender_type = models.CharField(max_length=10, choices=SENDER_TYPES)
    content = models.TextField(help_text="对话文本负载")
    
    # 时时对齐
    virtual_delivery_time = models.DateTimeField(default=timezone.now, help_text="赛博世界对齐手稿的时间戳")
    delay_ms = models.PositiveIntegerField(default=0, help_text="前端渲染动画所需的毫秒级延迟")

    class Meta:
        ordering = ['virtual_delivery_time', 'id']