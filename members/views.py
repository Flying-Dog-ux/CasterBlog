import json
import os

from urllib.parse import parse_qs

from django.http import HttpResponse, JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model

from .models import CharacterProfile, UserCharacterProgress
from .parser.md_renderer import simple_md_to_html


@login_required
def get_oicq_friend_list(request):
    """
    动态生成左侧好友栏的核心接口。
    同时区分已解锁角色、未解锁但可见角色，隐藏完全绝密的角色。
    """
    user = request.user
    all_characters = CharacterProfile.objects.all()

    friend_list_data = []

    for char in all_characters:
        progress = UserCharacterProgress.objects.filter(user=user, character=char).first()
        is_unlocked = progress.is_unlocked if progress else False

        if not is_unlocked and char.is_secret_character:
            continue

        friend_list_data.append({
            "slug": char.slug,
            "name": char.name if is_unlocked else "⚠️ 未知未授权链路",
            "identity": char.identity if is_unlocked else "ENCRYPTED / 锁定中",
            "is_unlocked": is_unlocked,
            "mood": char.baseline_mood_text if is_unlocked else "OFFLINE",
            "hint": "尚未建立信任握手信号。" if is_unlocked else f"提示：在阅读相关特定随笔时可能会捕获该角色的广播。"
        })

    return JsonResponse({"status": "success", "friends": friend_list_data})


def api_get_profile(request, slug):
    """前端点击角色时，用 Fetch 请求这个接口获取最新数据。"""
    character = get_object_or_404(CharacterProfile, slug=slug)

    data = {
        "slug": character.slug,
        "name": character.name,
        "identity": character.identity,
        "avatar_url": character.avatar_url,
        "live": {
            "status_text": character.baseline_mood_text,
            "personal_log_template": character.personal_log_template,
        },
    }
    return JsonResponse(data)


@csrf_exempt
def api_update_status(request):
    """管理员/脚本更新角色实时状态的接口。"""
    if request.method != 'POST':
        return HttpResponseBadRequest("Only POST allowed")

    if not getattr(request.user, "is_authenticated", False):
        return JsonResponse({"status": "error", "message": "请先登录"}, status=401)

    if not getattr(request.user, "is_staff", False):
        return JsonResponse({"status": "error", "message": "只有管理员可以更新状态"}, status=403)

    data = {}
    if request.content_type and request.content_type.startswith("application/json"):
        try:
            data = json.loads(request.body.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return HttpResponseBadRequest("Invalid JSON")
    else:
        body_text = request.body.decode("utf-8") if request.body else ""
        data = {}
        if body_text:
            try:
                parsed_body = parse_qs(body_text, keep_blank_values=True)
                data = {k: v[0] if len(v) == 1 else v for k, v in parsed_body.items()}
            except Exception:
                data = {}
            if not data:
                try:
                    data = json.loads(body_text)
                except Exception:
                    data = {}
            if not data and body_text.startswith("{'") and body_text.endswith("'}"):
                try:
                    import ast
                    parsed = ast.literal_eval(body_text)
                    if isinstance(parsed, dict):
                        data = parsed
                except Exception:
                    data = {}
        if not data:
            data = request.POST.dict() if request.POST else request.GET.dict()

    if not isinstance(data, dict):
        data = {}

    slug = data.get("slug") or data.get("character") or data.get("name") or request.GET.get("slug") or request.GET.get("character")
    if isinstance(slug, list):
        slug = slug[0]

    status_text = data.get("status_text") or data.get("baseline_mood_text") or data.get("mood")
    if isinstance(status_text, list):
        status_text = status_text[0]

    source = data.get("source", "API")
    if isinstance(source, list):
        source = source[0]

    if not slug or not status_text:
        return JsonResponse({"status": "error", "message": "Missing parameters", "debug": {"data": data, "query": request.GET.dict()}}, status=400)

    character = get_object_or_404(CharacterProfile, slug=slug)
    character.baseline_mood_text = status_text
    character.save(update_fields=["baseline_mood_text"])

    return JsonResponse({
        "status": "synchronized",
        "message": "状态已同步",
        "slug": character.slug,
        "status_text": character.baseline_mood_text,
        "source": source,
    })

def eval_story_condition(request):
    if request.method == "POST":
        data = json.loads(request.body)
        code_expr = data.get("code", "")
        response_time = data.get("response_time", 0) # 来自前端的点击开销
        
        # 🌟 核心优雅兼容：判定当前用户是否登录
        if request.user.is_authenticated:
            # 正常流程：从数据库读取该用户真实的数据
            # user_progress = UserCharacterProgress.objects.get(user=request.user, ...)
            favorability_value = request.user.profile.favorability # 示例
            unlocked_achievements = request.user.profile.achievements # 示例
        else:
            # 🕶️ 游客静态沙盒流程：不报错，直接去他浏览器的 Session 里捞数据！
            # 如果 Session 里没有，就初始化一套默认值（既保留了金手指，又好测试）
            if 'guest_favorability' not in request.session:
                request.session['guest_favorability'] = 60  # 给游客一个及格线好感度
                request.session['guest_achievements'] = []  # 初始成就为空
                
            favorability_value = request.session['guest_favorability']
            unlocked_achievements = request.session['guest_achievements']

        # 3. 扔进沙盒环境执行
        def has_achievement(slug):
            return slug in unlocked_achievements

        safe_context = {
            "favorability": favorability_value,
            "response_time": response_time,
            "has_achievement": has_achievement
        }
        
        try:
            evaluation_result = bool(eval(code_expr, {"__builtins__": None}, safe_context))
        except Exception:
            evaluation_result = False
            
        return JsonResponse({"result": evaluation_result})


# ── 剧本语法文档页 ────────────────────────────────────────

def syntax_help(request):
    syntax_path = os.path.join(
        os.path.dirname(__file__), "parser", "SYNTAX.md"
    )

    with open(syntax_path, "r", encoding="utf-8") as f:
        body = simple_md_to_html(f.read())

    return HttpResponse(
        f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>剧本语法规范</title>
<style>
  body {{ font-family: -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
         max-width:820px; margin:40px auto; padding:20px; line-height:1.75;
         color:#333; background:#fff; }}
  h1 {{ border-bottom:2px solid #417690; padding-bottom:8px; color:#417690; }}
  h2 {{ border-bottom:1px solid #ddd; padding-bottom:6px; margin-top:30px; color:#417690; }}
  h3 {{ margin-top:24px; color:#555; }}
  pre {{ background:#f5f5f5; padding:15px; border-radius:6px; overflow-x:auto; }}
  code {{ background:#f0f0f0; padding:2px 6px; border-radius:3px; font-size:14px; }}
  pre code {{ background:none; padding:0; }}
  ul {{ padding-left:24px; }}
  li {{ margin:6px 0; }}
  table {{ border-collapse:collapse; width:100%; margin:16px 0; }}
  th,td {{ border:1px solid #ddd; padding:8px 12px; text-align:left; }}
  th {{ background:#f5f5f5; }}
  hr {{ border:none; border-top:1px solid #eee; margin:24px 0; }}
  p {{ margin:12px 0; }}
  a {{ color:#417690; }}
</style></head>
<body>{body}</body></html>"""
    )