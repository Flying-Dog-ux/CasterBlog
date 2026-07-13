import os
import re


class StoryParser:
    """剧本解析器。

    三层流水线：
        read()       → 文件 → 字符串
        tokenize()   → 字符串 → token 列表
        build_ast()  → token 列表 → AST 字典
        parse()      → 入口，串起上面三步
    """

    SUPPORTED_EXTENSIONS = {'.txt', '.md', '.docx'}

    def __init__(self, path: str):
        self.path = path
        self.raw_text = ""
        self.warnings: list[str] = []   # tokenize/build_ast 过程中收集的警告

    # ═══════════════════════════════════════════════════════════════
    # 第 0 层：预处理 —— 把 { } 强制独立成行
    # ═══════════════════════════════════════════════════════════════

    @staticmethod
    def _normalize(raw_text: str) -> str:
        """确保每个花括号自己占一行，其余内容不受影响。"""
        text = re.sub(r'\{', '\n{\n', raw_text)
        text = re.sub(r'\}', '\n}\n', text)
        return text

    # ═══════════════════════════════════════════════════════════════
    # 第 1 层：读取 —— 文件系统 → 字符串
    # ═══════════════════════════════════════════════════════════════

    def read(self) -> str:
        ext = os.path.splitext(self.path)[1].lower()
        if ext in ('.txt', '.md'):
            with open(self.path, 'r', encoding='utf-8') as f:
                self.raw_text = f.read()
        elif ext == '.docx':
            from docx import Document
            doc = Document(self.path)
            self.raw_text = '\n'.join(
                para.text for para in doc.paragraphs
            )
        else:
            raise ValueError(
                f"不支持的文件格式: {ext}，仅支持 {self.SUPPORTED_EXTENSIONS}"
            )
        return self.raw_text

    # ═══════════════════════════════════════════════════════════════
    # 第 2 层：词法分析 —— 字符串 → token 流
    # ═══════════════════════════════════════════════════════════════

    def tokenize(self, raw_text: str) -> list[tuple[str, object]]:
        """
        一行一个 token（经 _normalize 后 { } 已独立）。
        token = (类型, 值)。
        """
        tokens = []

        for raw_line in self._normalize(raw_text).split('\n'):
            line = raw_line.strip()
            if not line:
                continue

            # ── 花括号永远是独立 token ──
            if line == '{':
                tokens.append(('LBRACE', '{'))
                continue
            if line == '}':
                tokens.append(('RBRACE', '}'))
                continue

            # ── 时间戳 [yyyy-mm-dd hh:mm:ss] ──
            m = re.match(
                r'^\[(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\]$', line
            )
            if m:
                tokens.append(('TIMESTAMP', m.group(1)))
                continue

            # ── bot 对话 << text ──
            m = re.match(r'^<<\s*(.*)', line)
            if m:
                tokens.append(('BOT', m.group(1).strip()))
                continue

            # ── user 对话 >> text ──
            m = re.match(r'^>>\s*(.*)', line)
            if m:
                tokens.append(('USER', m.group(1).strip()))
                continue

            # ── 延迟 /t+=数字/ ──
            m = re.match(r'^/t\+=(\d+)/$', line)
            if m:
                tokens.append(('DELAY', int(m.group(1))))
                continue

            # ── 条件触发 /(CODE)?/（兼容全角 ？）──
            m = re.match(r'^/\((.+)\)[?？]/$', line)
            if m:
                tokens.append(('COND', m.group(1).strip()))
                continue

            # ── 结局 /ENDING?/（兼容全角 ？）──
            if re.match(r'^/ENDING[?？]/$', line):
                tokens.append(('ENDING', None))
                continue

            # ── else 分支 /else/ ──
            if re.match(r'^/else/$', line):
                tokens.append(('ELSE', None))
                continue

            # ── 成就 /ACHIEVEMENT "slug"/ ──
            m = re.match(r'^/ACHIEVEMENT\s+"([^"]+)"/$', line)
            if m:
                tokens.append(('ACHIEVEMENT', m.group(1).strip()))
                continue

            # ── 分支选项 ->NAME ──
            m = re.match(r'^->(.+)', line)
            if m:
                tokens.append(('OPTION', m.group(1).strip()))
                continue

            # ── 剩余内容 → 块标签（block label）──
            # 如果看起来像语法关键字但没匹配上 → 可能是拼写错误
            if re.match(r'^[/\\#@!~<>\-]', line):
                self.warnings.append(
                    f"第 {len(tokens)} 个 token 附近，无法识别的语法: "
                    f"'{line[:60]}' — 是否拼写有误？"
                )
            tokens.append(('LABEL', line))

        return tokens

    # ═══════════════════════════════════════════════════════════════
    # 第 3 层：语法分析 —— token 流 → AST（栈式解析）
    # ═══════════════════════════════════════════════════════════════

    def build_ast(self, tokens: list[tuple[str, object]]) -> dict:
        """
        栈式解析：
          - 遇 LBRACE → 压栈（保存当前上下文，切到新收集区）
          - 遇 RBRACE → 弹栈（把收集到的内容打包，恢复父上下文）
          - 其他 token → 追加到当前收集区
        """
        ast: dict[str, list] = {
            "threads": [],      # 主线：按 TIMESTAMP 分段的节点列表
            "blocks": {},       # 命名块：{ 标签名: segments列表 }
        }

        stack: list[dict] = []              # 上下文栈
        current_node: dict | None = None    # 当前主线节点
        collector: list = ast["threads"]    # 当前 segment 往哪塞

        i = 0
        while i < len(tokens):
            t_type, t_val = tokens[i]

            # ── 时间戳 → 新建主线节点 ──
            if t_type == 'TIMESTAMP':
                current_node = {
                    "timestamp": t_val,
                    "segments": [],
                }
                ast["threads"].append(current_node)
                collector = current_node["segments"]
                i += 1

            # ── bot / user 对话 ──
            elif t_type in ('BOT', 'USER'):
                collector.append({
                    "type": "bot" if t_type == 'BOT' else "user",
                    "text": t_val,
                })
                i += 1

            # ── 延迟 ──
            elif t_type == 'DELAY':
                collector.append({"type": "delay", "ms": t_val})
                i += 1

            # ── 分支选项（连续多个 OPTION 合并成一个 options 组）──
            elif t_type == 'OPTION':
                choices = []
                while i < len(tokens) and tokens[i][0] == 'OPTION':
                    label = tokens[i][1]
                    choices.append({"label": label, "goto": label})
                    i += 1
                collector.append({
                    "type": "options",
                    "choices": choices,
                })

            # ── 块标签 NAME { ... } ──
            elif t_type == 'LABEL':
                label_name = str(t_val)
                i += 1

                if i < len(tokens) and tokens[i][0] == 'LBRACE':
                    i += 1  # 吞掉 LBRACE
                    stack.append({
                        "kind": "block",
                        "name": label_name,
                        "parent": collector,
                    })
                    collector = []   # 切换到新收集区
                else:
                    # LABEL 后没有跟 {，当作普通文本忽略（或报错）
                    pass

            # ── 条件 /(CODE)?/ { ... } ──
            elif t_type == 'COND':
                code = str(t_val)
                i += 1

                if i < len(tokens) and tokens[i][0] == 'LBRACE':
                    i += 1
                    stack.append({
                        "kind": "condition",
                        "code": code,
                        "parent": collector,
                    })
                    collector = []
                else:
                    # 没有块体，只存条件代码
                    collector.append({"type": "condition", "code": code})

            # ── 结局 /ENDING?/ { ... } ──
            elif t_type == 'ENDING':
                i += 1

                if i < len(tokens) and tokens[i][0] == 'LBRACE':
                    i += 1
                    stack.append({
                        "kind": "ending",
                        "parent": collector,
                    })
                    collector = []
                else:
                    collector.append({"type": "ending", "messages": []})

            # ── /else/ { ... }（挂到前一个 COND 上）──
            elif t_type == 'ELSE':
                i += 1

                if i < len(tokens) and tokens[i][0] == 'LBRACE':
                    i += 1
                    # 找当前 collector 里最后一个 condition
                    target = None
                    for item in reversed(collector):
                        if isinstance(item, dict) and item.get("type") == "condition":
                            target = item
                            break
                    if target is None:
                        self.warnings.append(
                            "发现悬空的 /else/：前面没有可匹配的条件语句"
                        )
                    stack.append({
                        "kind": "else_block",
                        "target": target,
                        "parent": collector,
                    })
                    collector = []
                else:
                    self.warnings.append("/else/ 后面缺少 { } 块体")

            # ── /ACHIEVEMENT "slug"/ { ... } ──
            elif t_type == 'ACHIEVEMENT':
                slug = str(t_val)
                i += 1

                if i < len(tokens) and tokens[i][0] == 'LBRACE':
                    i += 1
                    stack.append({
                        "kind": "achievement",
                        "id": slug,
                        "parent": collector,
                    })
                    collector = []
                else:
                    collector.append({"type": "achievement", "id": slug})

            # ── 孤立的 { （不跟在 LABEL/COND/ENDING 后面）──
            elif t_type == 'LBRACE':
                # 当作匿名块处理：压栈但不记名字
                stack.append({
                    "kind": "anonymous",
                    "parent": collector,
                })
                collector = []
                i += 1

            # ── } → 弹栈打包 ──
            elif t_type == 'RBRACE':
                if stack:
                    frame = stack.pop()
                    content = collector  # 当前收集区就是块内容

                    if frame["kind"] == "block":
                        ast["blocks"][frame["name"]] = content
                    elif frame["kind"] == "condition":
                        frame["parent"].append({
                            "type": "condition",
                            "code": frame["code"],
                            "block": content,
                        })
                    elif frame["kind"] == "ending":
                        frame["parent"].append({
                            "type": "ending",
                            "block": content,
                        })
                    elif frame["kind"] == "anonymous":
                        # 匿名块：直接把内容放回父级
                        frame["parent"].extend(content)
                    elif frame["kind"] == "else_block":
                        if frame["target"] is not None:
                            frame["target"]["else_block"] = content
                    elif frame["kind"] == "achievement":
                        frame["parent"].append({
                            "type": "achievement",
                            "id": frame["id"],
                            "block": content,
                        })

                    collector = frame["parent"]  # 恢复父级收集区
                i += 1

        return ast

    # ═══════════════════════════════════════════════════════════════
    # 入口
    # ═══════════════════════════════════════════════════════════════

    def parse(self) -> tuple[dict, str | None]:
        """完整流水线：读 → 拆 → 拼 → 返回 (AST, 警告信息或None)"""
        self.read()
        tokens = self.tokenize(self.raw_text)
        ast = self.build_ast(tokens)

        if self.warnings:
            warning_msg = "解析成功，但有警告：\n" + "\n".join(self.warnings)
            return ast, warning_msg
        return ast, None


# ═══════════════════════════════════════════════════════════════════
# 本地测试入口：python -m members.parser.parser
# 或者：    python members/parser/parser.py
# ═══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import json
    import sys

    # 默认测试文件，也可以命令行指定
    if len(sys.argv) > 1:
        test_file = sys.argv[1]
    else:
        test_file = os.path.join(os.path.dirname(__file__), "test_script_v3.txt")

    print(f"{'=' * 60}")
    print(f"  StoryParser 本地测试")
    print(f"  文件: {test_file}")
    print(f"{'=' * 60}")

    parser = StoryParser(test_file)

    # ── 第一层：读取 ──
    raw = parser.read()
    print(f"\n{'─' * 40}")
    print(f"  [1/3] read() → {len(raw)} 字符")
    print(f"{'─' * 40}")
    print(raw)

    # ── 第二层：词法分析 ──
    tokens = parser.tokenize(raw)
    print(f"\n{'─' * 40}")
    print(f"  [2/3] tokenize() → {len(tokens)} 个 token")
    print(f"{'─' * 40}")
    for i, (ttype, tval) in enumerate(tokens):
        val_str = repr(tval)
        if len(val_str) > 60:
            val_str = val_str[:57] + "..."
        print(f"  {i:3d}  {ttype:12s}  {val_str}")

    # ── 第三层：语法分析 ──
    ast, warnings = parser.build_ast(tokens), parser.warnings
    print(f"\n{'─' * 40}")
    print(f"  [3/3] build_ast() → AST")
    print(f"{'─' * 40}")
    if warnings:
        print(f"  !! 警告: {len(warnings)} 条")
        for w in warnings:
            print(f"    {w}")
        print()
    print(f"  threads: {len(ast['threads'])} 个时间线节点")
    for ti, thread in enumerate(ast["threads"]):
        print(f"    [{ti}] {thread.get('timestamp', '(无时间戳)')}"
              f"  —  {len(thread['segments'])} segments")
    print(f"  blocks:  {len(ast['blocks'])} 个命名块")
    for name, segs in ast["blocks"].items():
        print(f"    [{name}]  {len(segs)} segments")

    print(f"\n{'─' * 40}")
    print(f"  完整 AST JSON:")
    print(f"{'─' * 40}")
    print(json.dumps(ast, ensure_ascii=False, indent=2))
    print(f"\n{'=' * 60}")
    print(f"  测试完成 [OK]")
    print(f"{'=' * 60}")
