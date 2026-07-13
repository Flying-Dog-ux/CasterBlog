import markdown
from django.shortcuts import render, get_object_or_404
from .models import Article

def article_detail(request, sequence):
    # 1. 根据序号获取文章，如果没有则报404
    article = get_object_or_404(Article, sequence=sequence)
    
    # 2. 配置 Markdown 解析器
    # 'extra' 插件极其重要：它支持表格、代码块，以及把 "---" 解析为标准横线 <hr>
    md_parser = markdown.Markdown(extensions=[
        'extra',          # 基础扩展（含自动分页用的 <hr>）
        'codehilite',     # 代码高亮（备用）
        'toc',            # 目录支持（备用）
    ])
    
    # 3. 将原生 Markdown 转化为 HTML
    html_content = md_parser.convert(article.content)
    
    # 4. 送入你的案头密札阅读界面 (Newyoungs.html)
    return render(request, 'articles/Newyoungs.html', {
        'article': article,
        'html_content': html_content, # 传递解析后的真实HTML
    })

def archive_list(request):
    # 归档列表展示（备用）
    articles = Article.objects.all()
    return render(request, 'articles/archive.html', {'articles': articles})