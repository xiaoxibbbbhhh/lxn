# 自动生成 10 个统一风格的 HTML 页面（适配 index.html 在根目录的结构）
pages = {
    "Page/ai.html": "我的AI体",
    "Page/history.html": "个人历史",
    "Page/liru.html": "砺儒",
    "Page/sziit.html": "sziit回忆",
    "Page/travel.html": "旅途回忆",
    "Page/family-friends.html": "亲朋好友回忆",
    "Page/documents.html": "文档",
    "Page/china-foreign.html": "中外",
    "Page/collection.html": "朝花夕拾",
    "Page/projects.html": "我的项目"
}

# 统一模板：带深色模式 + 正确返回主页路径 + 完整样式
html_template = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        :root {{
            --bg: #f5f5f5;
            --card-bg: #ffffff;
            --text: #333;
            --border: #ddd;
        }}

        [data-theme="dark"] {{
            --bg: #121212;
            --card-bg: #1e1e1e;
            --text: #ffffff;
            --border: #333;
        }}

        body {{
            padding: 20px;
            background: var(--bg);
            color: var(--text);
            transition: 0.3s;
            font-family: sans-serif;
        }}

        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 30px;
        }}

        .back-btn {{
            display: inline-block;
            padding: 10px 16px;
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 10px;
            text-decoration: none;
            color: var(--text);
            font-weight: bold;
        }}

        #themeToggle {{
            background: none;
            border: none;
            font-size: 24px;
            cursor: pointer;
        }}

        .content {{
            text-align: center;
            margin-top: 60px;
            font-size: 22px;
            font-weight: bold;
        }}
    </style>
</head>
<body>

    <div class="header">
        <!-- 修正路径：../ 表示返回上一级目录（根目录），找到 index.html -->
        <a href="../index.html" class="back-btn">← 返回主页</a>
        <button id="themeToggle">🌞</button>
    </div>

    <div class="content">
        <h1>{title}</h1>
    </div>

    <script>
        const toggle = document.getElementById('themeToggle');
        const html = document.documentElement;

        toggle.addEventListener('click', () => {{
            if (html.getAttribute('data-theme') === 'dark') {{
                html.removeAttribute('data-theme');
                toggle.textContent = '🌞';
            }} else {{
                html.setAttribute('data-theme', 'dark');
                toggle.textContent = '🌙';
            }}
        }});
    </script>
</body>
</html>
"""

# 开始生成（自动创建Page文件夹内的文件）
import os
for filename, title in pages.items():
    # 自动创建文件夹（如果不存在）
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_template.format(title=title))

print("✅ 10 个页面已全部生成完成！返回主页路径已修正，可正常跳转！")