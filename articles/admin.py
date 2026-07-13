# articles/admin.py
from django.contrib import admin
from .models import Article

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    # 1. 在后台列表页展示哪些列
    list_display = ('sequence', 'title', 'category', 'created_at', 'updated_at')
    
    # 2. 点击哪些列可以进入编辑页（默认是第一列，这里改成点击标题进入）
    list_display_links = ('title',)
    
    # 3. 允许在列表页直接双击修改的字段（极简流修bug神器）
    list_editable = ('sequence', 'category')
    
    # 4. 右侧侧边栏提供按分类过滤的功能
    list_filter = ('category', 'created_at')
    
    # 5. 顶部搜索框：支持按标题、正文、分类进行模糊搜索
    search_fields = ('title', 'content', 'category')
    
    # 6. 后台默认的排序方式（按序号从小到大）
    ordering = ('sequence',)

    # 7. 优化后台录入界面：让正文的 Textarea 变得更大更适合写 Markdown
    formfield_overrides = {
        # 如果以后想引入更高级的 Markdown 编辑器，可以在这里挂载
    }