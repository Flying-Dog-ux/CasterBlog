"""微型 Markdown → HTML 渲染器。

只处理基础语法：标题、代码块、列表、表格、行内 code/bold。
不依赖任何第三方库。
"""

import re as _re
from html import escape as _escape


def simple_md_to_html(md_text: str) -> str:
    lines = md_text.split('\n')
    out, i = [], 0

    while i < len(lines):
        line = lines[i]

        # 代码块 ```
        if line.strip().startswith('```'):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            out.append(f'<pre><code>{_escape("\n".join(code_lines))}</code></pre>')
            i += 1
            continue

        # 标题
        if line.startswith('### '):
            out.append(f'<h3>{_escape(line[4:])}</h3>')
            i += 1; continue
        if line.startswith('## '):
            out.append(f'<h2>{_escape(line[3:])}</h2>')
            i += 1; continue
        if line.startswith('# '):
            out.append(f'<h1>{_escape(line[2:])}</h1>')
            i += 1; continue

        # 无序列表
        m = _re.match(r'^- (.+)', line)
        if m:
            items = []
            while i < len(lines) and _re.match(r'^- (.+)', lines[i]):
                items.append(f'<li>{_escape(_re.match(r"^- (.+)", lines[i]).group(1))}</li>')
                i += 1
            out.append(f'<ul>{"".join(items)}</ul>')
            continue

        # 分隔线
        if line.strip() == '---':
            out.append('<hr>')
            i += 1; continue

        # 表格
        if '|' in line and line.strip().startswith('|'):
            tbl = []
            while i < len(lines) and '|' in lines[i]:
                tbl.append([c.strip() for c in lines[i].split('|')[1:-1]])
                i += 1
            if tbl:
                html = '<table><thead><tr>'
                for c in tbl[0]:
                    html += f'<th>{_escape(c)}</th>'
                html += '</tr></thead><tbody>'
                start = 2 if len(tbl) > 1 and _re.match(r'^[-:]+$', tbl[1][0]) else 1
                for row in tbl[start:]:
                    html += '<tr>' + ''.join(f'<td>{_escape(c)}</td>' for c in row) + '</tr>'
                html += '</tbody></table>'
                out.append(html)
            continue

        # 空行
        if not line.strip():
            i += 1; continue

        # 行内格式 + 普通段落
        line = _re.sub(r'`([^`]+)`', r'<code>\1</code>', line)
        line = _re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', line)
        out.append(f'<p>{line}</p>')
        i += 1

    return '\n'.join(out)
