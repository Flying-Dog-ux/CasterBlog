from django.db import models
from django.contrib.auth.models import User

class TerminalMedia(models.Model):
    SOURCE_CHOICES = [
        ('SYSTEM', '核心系统配置'),  # 你的57个默认背景
        ('USER', '外部链路投递')     # 用户上传
    ]

    # 1. 基础信息区
    title = models.CharField('多媒体名称', max_length=100)
    intro = models.TextField('数据简介', blank=True, null=True, help_text='展示在主面板的歌曲/视频简介')
    artist = models.CharField('创作者/干员', max_length=100, default='Siren Records', help_text='留空则在前端隐去')
    track_code = models.CharField('战术识别码', max_length=20, unique=True, help_text='例如: MSR-01')
    bpm = models.IntegerField('BPM速率', default=120, help_text='用于同步终端UI的闪烁节奏')

    # 2. 资源路由区 (支持直接放本站相对路径或外链)
    video_url = models.CharField('视频流地址', max_length=500)
    cover_url = models.CharField('缩略图/封面地址', max_length=500)

    # 3. 🌟 5秒试听核心控制区
    preview_start = models.FloatField('采样起始点(秒)', default=0.0, help_text='试听时从第几秒开始放')
    preview_duration = models.FloatField('采样持续时间(秒)', default=5.0, help_text='默认循环5秒')

    # 4. 权限与追溯区
    source_type = models.CharField('数据源属性', max_length=10, choices=SOURCE_CHOICES, default='SYSTEM')
    uploader_name = models.CharField('上报干员昵称', max_length=50, default='SYSTEM', help_text='默认用户昵称，可手动更改')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='关联系统用户')
    
    # 5. 安全防火墙
    is_approved = models.BooleanField('通过安全审查', default=False, help_text='系统默认视频勾选，用户投递需要后台审核')
    created_at = models.DateTimeField('数据同步时间', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = '终端多媒体数据'

    def __str__(self):
        return f"[{self.track_code}] {self.title}"