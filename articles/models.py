from django.db import models

class Article(models.Model):
    # 核心：文章序号，从1开始，且不能重复
    sequence = models.IntegerField(unique=True, verbose_name="文章序号", help_text="主页跳转对应的数字，如 1")
    title = models.CharField(max_length=200, verbose_name="文章标题")
    category = models.CharField(max_length=100, default="新青年", verbose_name="文章分类")
    
    # 存放原生 Markdown 文本
    # 💡 小技巧：在写文章时，Markdown里的 "---" 会被解析为 <hr> 标签，
    # 从而完美触发你前端代码里的 .split(/<hr\s*\/?>/i) 自动分页机制！
    content = models.TextField(verbose_name="Markdown正文内容", help_text="使用 --- 来作为书页的分页符")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="撰写时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="最后修改")

    class Meta:
        ordering = ['sequence'] # 默认按照序号从小到大排序
        verbose_name = "密札文章"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"[{self.sequence}] ({self.category}) {self.title}"