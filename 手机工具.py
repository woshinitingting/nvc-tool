# -*- coding: utf-8 -*-
"""
NVC 图文 · 手机版工具
部署后手机浏览器打开即可使用：聊天想内容 + 一键生成图文
"""
import sys, os, io, json, base64, zipfile, re

PROJECT = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT)

_orig_stdout = sys.stdout

from PIL import Image
from flask import Flask, render_template_string, request, jsonify, send_file

# 导入生成能力
from 生成图文 import (
    slide_cover, slide_chat, slide_concept, slide_takeaways,
    W, H,
)

sys.stdout = _orig_stdout
if sys.platform == "win32" and hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

app = Flask(__name__)

# ═══════════════════════════════════════════════════════
#  API: Claude 聊天代理
# ═══════════════════════════════════════════════════════
ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"

SYSTEM_PROMPT = """你是一个 NVC 非暴力沟通内容助手。帮用户创作小红书/抖音图文内容。

你需要帮用户生成以下内容：
1. 封面标题（10字以内，有冲击力）
2. Hook 文字（两行，引出痛点）
3. 错误对话（3-4条微信消息，充满评判和指责）
4. NVC 概念（标题+描述+错误示例+正确示例）
5. 正确对话（4-5条微信消息，用NVC方式沟通）
6. 三条要点总结
7. 小红书文案（含标题、正文、标签）
8. 抖音文案（精简版）

用户只需要描述场景，比如 "情侣吵架，对方老玩手机"，你就要生成全部内容。

所有回复必须是 JSON 格式：
{
  "title": "封面标题",
  "hook": "第一行\\n第二行",
  "header_name": "聊天名称",
  "bad_messages": [
    {"type":"timestamp","text":"下午 3:42"},
    {"text":"消息内容","side":"right","name":"名字","avatar_color":"#FF6B81","highlight":"red","label":"x 标签"}
  ],
  "concept": {"title":"概念标题","description":"描述","example_bad":"错误例子","example_good":"正确例子"},
  "good_messages": [...],
  "takeaways": ["要点1","要点2","要点3"],
  "cta": "收藏 + 转发给需要的人",
  "xiaohongshu_caption": {"title":"标题","body":"正文","hashtags":["标签1","标签2"]},
  "douyin_caption": {"title":"标题","body":"正文","hashtags":["标签1","标签2"]}
}"""


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.json
    api_key = data.get("api_key", "")
    user_message = data.get("message", "")
    history = data.get("history", [])

    if not api_key:
        return jsonify({"error": "请先设置 API Key"}), 400

    messages = [
        {"role": "user", "content": user_message}
    ]
    # 如有历史对话，作为上下文
    if history:
        ctx = []
        for h in history[-6:]:  # 最近 6 条
            ctx.append({"role": h["role"], "content": h["content"]})
        messages = ctx + messages

    try:
        import urllib.request

        body = json.dumps({
            "model": "claude-sonnet-4-6",
            "max_tokens": 4096,
            "system": SYSTEM_PROMPT,
            "messages": messages,
        }).encode("utf-8")

        req = urllib.request.Request(ANTHROPIC_API_URL, body, {
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        })

        resp = urllib.request.urlopen(req, timeout=60)
        result = json.loads(resp.read().decode("utf-8"))
        reply_text = result["content"][0]["text"]

        # 尝试解析 JSON
        try:
            json_match = re.search(r'\{.*\}', reply_text, re.DOTALL)
            if json_match:
                content_data = json.loads(json_match.group())
                return jsonify({"text": reply_text, "data": content_data})
        except:
            pass

        return jsonify({"text": reply_text, "data": None})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ═══════════════════════════════════════════════════════
#  API: 生成图文
# ═══════════════════════════════════════════════════════
@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.json

    cover = data.get("cover", {})
    bad_chat = data.get("bad_chat", {})
    concept = data.get("concept", {})
    good_chat = data.get("good_chat", {})
    takeaways = data.get("takeaways", {})
    illu_file = data.get("illustration", "对峙.png")

    images = {}

    # Slide 1
    illu = None
    illu_path = os.path.join(PROJECT, illu_file)
    if os.path.exists(illu_path):
        illu = Image.open(illu_path).convert("RGB")
    images["01_封面"] = slide_cover(
        cover.get("title", ""), cover.get("hook", ""), illustration=illu)

    # Slide 2
    images["02_错误对话"] = slide_chat(
        bad_chat.get("messages", []),
        bad_chat.get("header_name", "聊天"),
        badge_text=bad_chat.get("badge", "错误示范"),
        badge_color="red")

    # Slide 3
    images["03_概念卡"] = slide_concept(
        concept.get("title", ""),
        concept.get("description", ""),
        concept.get("example_bad", ""),
        concept.get("example_good", ""))

    # Slide 4
    images["04_正确对话"] = slide_chat(
        good_chat.get("messages", []),
        good_chat.get("header_name", "聊天"),
        badge_text=good_chat.get("badge", "正确示范"),
        badge_color="green")

    # Slide 5
    images["05_要点总结"] = slide_takeaways(
        takeaways.get("takeaways", []),
        takeaways.get("cta", ""))

    # 打包 ZIP
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, img in images.items():
            img_bytes = io.BytesIO()
            img.save(img_bytes, format="PNG", quality=90)
            zf.writestr("{}.png".format(name), img_bytes.getvalue())

        # 文案
        caps = data.get("captions", {})
        for plat, key in [("xiaohongshu", "小红书"), ("douyin", "抖音")]:
            cap = caps.get(plat, {})
            if cap:
                txt = "【{}】\n\n{}\n\n".format(cap.get("title", ""), cap.get("body", ""))
                txt += "标签：\n" + " ".join("#" + t for t in cap.get("hashtags", []))
                zf.writestr("{}文案.txt".format(key), txt.encode("utf-8"))

    buf.seek(0)
    return send_file(buf, mimetype="application/zip", as_attachment=True,
                     download_name="NVC图文.zip")


# ═══════════════════════════════════════════════════════
#  API: 预览单张图
# ═══════════════════════════════════════════════════════
@app.route("/api/preview", methods=["POST"])
def api_preview():
    data = request.json
    slide_type = data.get("type", "")
    img = None

    if slide_type == "cover":
        illu = None
        p = os.path.join(PROJECT, data.get("illustration", "对峙.png"))
        if os.path.exists(p):
            illu = Image.open(p).convert("RGB")
        img = slide_cover(data.get("title", ""), data.get("hook", ""), illustration=illu)
    elif slide_type == "bad_chat":
        img = slide_chat(data.get("messages", []), data.get("header_name", "聊天"),
                         badge_text=data.get("badge", "错误示范"), badge_color="red")
    elif slide_type == "concept":
        img = slide_concept(data.get("title", ""), data.get("description", ""),
                            data.get("example_bad", ""), data.get("example_good", ""))
    elif slide_type == "good_chat":
        img = slide_chat(data.get("messages", []), data.get("header_name", "聊天"),
                         badge_text=data.get("badge", "正确示范"), badge_color="green")
    elif slide_type == "takeaways":
        img = slide_takeaways(data.get("takeaways", []), data.get("cta", ""))

    if img:
        buf = io.BytesIO()
        img.save(buf, format="PNG", quality=85)
        b64 = base64.b64encode(buf.getvalue()).decode()
        return jsonify({"image": b64})
    return jsonify({"error": "unknown type"}), 400


# ═══════════════════════════════════════════════════════
#  手机版主页面
# ═══════════════════════════════════════════════════════
HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0,user-scalable=no">
<title>NVC 图文工具</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:"PingFang SC","Microsoft YaHei",sans-serif;background:#F5F0EB;color:#333;max-width:500px;margin:0 auto;min-height:100vh}
.header{background:#1A1410;color:#FFF;padding:16px;text-align:center;font-size:18px;font-weight:bold;position:sticky;top:0;z-index:10}
.tabs{display:flex;background:#1A1410}
.tab{flex:1;padding:12px;text-align:center;color:#999;font-size:14px;border:none;background:none;cursor:pointer;border-bottom:2px solid transparent}
.tab.active{color:#FFF;border-bottom-color:#FF4757}
.page{display:none;padding:16px;padding-bottom:40px}
.page.active{display:block}

/* Chat */
.chat-box{background:#FFF;border-radius:12px;padding:12px;min-height:300px;max-height:50vh;overflow-y:auto;margin-bottom:12px}
.msg{margin-bottom:12px;max-width:90%}
.msg.user{margin-left:auto;text-align:right}
.msg.user .bubble{background:#FF4757;color:#FFF;border-radius:16px 4px 16px 16px;padding:10px 14px;display:inline-block;text-align:left}
.msg.assistant .bubble{background:#F0EDE8;border-radius:4px 16px 16px 16px;padding:10px 14px;display:inline-block}
.chat-input{display:flex;gap:8px}
.chat-input input{flex:1;padding:12px;border:1px solid #DDD;border-radius:24px;font-size:16px}
.chat-input button{background:#FF4757;color:#FFF;border:none;padding:12px 20px;border-radius:24px;font-size:16px;cursor:pointer}

/* Settings */
.section{margin-bottom:16px}
.section label{display:block;font-size:13px;color:#888;margin-bottom:4px}
.section input,.section textarea{width:100%;padding:10px;border:1px solid #DDD;border-radius:8px;font-size:15px;font-family:inherit}
.section textarea{min-height:80px;resize:vertical}
.row{display:flex;gap:8px}
.row>*{flex:1}

/* Preview */
.preview-list{display:flex;flex-wrap:wrap;gap:8px;justify-content:center}
.preview-card{width:48%;background:#FFF;border-radius:8px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.1)}
.preview-card img{width:100%;display:block}
.preview-card .label{padding:6px;font-size:11px;color:#888;text-align:center}

/* Buttons */
.btn{display:block;width:100%;padding:14px;border:none;border-radius:12px;font-size:17px;font-weight:bold;cursor:pointer;text-align:center;margin-top:8px}
.btn-red{background:#FF4757;color:#FFF}
.btn-outline{background:#FFF;color:#FF4757;border:2px solid #FF4757}
.btn-dark{background:#1A1410;color:#FFF}
.btn:disabled{opacity:.5}

.toast{position:fixed;bottom:80px;left:50%;transform:translateX(-50%);background:#333;color:#FFF;padding:12px 24px;border-radius:24px;font-size:14px;z-index:100;display:none}
.settings-hint{font-size:12px;color:#999;margin-top:4px}
pre.code{background:#F0EDE8;padding:8px;border-radius:8px;font-size:12px;overflow-x:auto;white-space:pre-wrap;max-height:200px;overflow-y:auto}
</style>
</head>
<body>

<div class="header">NVC 图文工具</div>

<div class="tabs">
  <button class="tab active" data-page="chat">💬 聊天想内容</button>
  <button class="tab" data-page="generate">📝 编辑生成</button>
  <button class="tab" data-page="preview">🖼 预览</button>
  <button class="tab" data-page="settings">⚙ API Key</button>
</div>

<!-- Chat -->
<div class="page active" id="page-chat">
  <div class="chat-box" id="chatBox">
    <div class="msg assistant"><div class="bubble">你好！告诉我你想做什么场景的 NVC 内容，比如 "情侣吵架，对方老玩手机"，我帮你生成全部图文内容~</div></div>
  </div>
  <div class="chat-input">
    <input id="chatInput" placeholder="描述你的场景...">
    <button onclick="sendChat()">发送</button>
  </div>
  <div style="margin-top:12px">
    <button class="btn btn-outline" onclick="useLastData()" id="btnUseData" style="display:none">用这个数据生成图文</button>
  </div>
  <pre class="code" id="chatData" style="display:none;margin-top:8px"></pre>
</div>

<!-- Generate -->
<div class="page" id="page-generate">
  <div class="section">
    <label>封面标题</label>
    <input id="cfgTitle" placeholder="一句话毁掉一段关系">
  </div>
  <div class="section">
    <label>Hook 文字（\\n 换行）</label>
    <input id="cfgHook" placeholder="第一行\n第二行">
  </div>
  <div class="section">
    <label>聊天名称</label>
    <input id="cfgHeader" value="小美 & 大伟">
  </div>
  <div class="section">
    <label>错误对话（JSON）</label>
    <textarea id="cfgBad"></textarea>
  </div>
  <div class="section">
    <label>概念卡</label>
    <div class="row">
      <input id="cfgConceptTitle" placeholder="概念标题">
      <input id="cfgConceptDesc" placeholder="描述">
    </div>
    <div class="row" style="margin-top:4px">
      <input id="cfgBadExample" placeholder="错误示例">
      <input id="cfgGoodExample" placeholder="正确示例">
    </div>
  </div>
  <div class="section">
    <label>正确对话（JSON）</label>
    <textarea id="cfgGood"></textarea>
  </div>
  <div class="section">
    <label>要点总结（一行一个）</label>
    <textarea id="cfgTakeaways" placeholder="用「我看到」代替「你总是」"></textarea>
  </div>
  <button class="btn btn-red" onclick="generateAll()">下载全部图文 (ZIP)</button>
  <button class="btn btn-outline" onclick="previewAll()">刷新预览</button>
</div>

<!-- Preview -->
<div class="page" id="page-preview">
  <div class="preview-list" id="previewList"></div>
</div>

<!-- Settings -->
<div class="page" id="page-settings">
  <div class="section">
    <label>Anthropic API Key</label>
    <input id="apiKey" type="password" placeholder="sk-ant-...">
    <div class="settings-hint">你的 API Key 只存在手机浏览器本地，不会上传到任何服务器（除了直接发给 Anthropic 用于聊天）。</div>
  </div>
  <button class="btn btn-dark" onclick="saveSettings()">保存设置</button>
  <div class="settings-hint" style="margin-top:12px">
    获取 API Key：console.anthropic.com → API Keys
  </div>
</div>

<div class="toast" id="toast"></div>

<script>
// ═══════════ State ═══════════
let chatHistory = [];
let lastGeneratedData = null;

// ═══════════ Init ═══════════
document.querySelectorAll('.tab').forEach(t => {
  t.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    t.classList.add('active');
    document.getElementById('page-' + t.dataset.page).classList.add('active');
    if (t.dataset.page === 'preview') previewAll();
  });
});

document.getElementById('apiKey').value = localStorage.getItem('nvc_api_key') || '';

document.getElementById('chatInput').addEventListener('keydown', e => {
  if (e.key === 'Enter') sendChat();
});

// ═══════════ Chat ═══════════
async function sendChat() {
  const input = document.getElementById('chatInput');
  const msg = input.value.trim();
  if (!msg) return;

  const apiKey = localStorage.getItem('nvc_api_key');
  if (!apiKey) {
    toast('请先在 ⚙ API Key 页面设置你的 Key');
    return;
  }

  addChatMsg('user', msg);
  input.value = '';
  chatHistory.push({role: 'user', content: msg});

  const thinkingDiv = addChatMsg('assistant', '思考中...');

  try {
    const resp = await fetch('/api/chat', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({api_key: apiKey, message: msg, history: chatHistory})
    });
    const data = await resp.json();
    thinkingDiv.remove();

    if (data.error) {
      addChatMsg('assistant', '出错: ' + data.error);
    } else {
      addChatMsg('assistant', data.text.replace(/\{[\s\S]*\}/g, '').trim() || data.text);
      chatHistory.push({role: 'assistant', content: data.text});

      if (data.data) {
        lastGeneratedData = data.data;
        document.getElementById('btnUseData').style.display = 'block';
        document.getElementById('chatData').textContent = JSON.stringify(data.data, null, 2);
        document.getElementById('chatData').style.display = 'block';
      }
    }
  } catch(e) {
    thinkingDiv.remove();
    addChatMsg('assistant', '网络错误: ' + e.message);
  }

  document.getElementById('chatBox').scrollTop = 99999;
}

function addChatMsg(role, text) {
  const div = document.createElement('div');
  div.className = 'msg ' + role;
  div.innerHTML = '<div class="bubble">' + text.replace(/\n/g, '<br>') + '</div>';
  document.getElementById('chatBox').appendChild(div);
  document.getElementById('chatBox').scrollTop = 99999;
  return div;
}

function useLastData() {
  if (!lastGeneratedData) return;
  const d = lastGeneratedData;

  document.getElementById('cfgTitle').value = d.title || '';
  document.getElementById('cfgHook').value = (d.hook || '').replace(/\\n/g, '\n');
  document.getElementById('cfgHeader').value = d.header_name || '聊天';
  document.getElementById('cfgBad').value = JSON.stringify(d.bad_messages || [], null, 2);
  document.getElementById('cfgConceptTitle').value = (d.concept || {}).title || '';
  document.getElementById('cfgConceptDesc').value = (d.concept || {}).description || '';
  document.getElementById('cfgBadExample').value = (d.concept || {}).example_bad || '';
  document.getElementById('cfgGoodExample').value = (d.concept || {}).example_good || '';
  document.getElementById('cfgGood').value = JSON.stringify(d.good_messages || [], null, 2);
  document.getElementById('cfgTakeaways').value = (d.takeaways || []).join('\n');

  // Switch to generate tab
  document.querySelectorAll('.tab')[1].click();
  toast('数据已填入，点击生成即可');
}

// ═══════════ Generate ═══════════
async function generateAll() {
  const btn = event.target;
  btn.disabled = true;
  btn.textContent = '生成中...';

  try {
    const badMsgs = JSON.parse(document.getElementById('cfgBad').value || '[]');
    const goodMsgs = JSON.parse(document.getElementById('cfgGood').value || '[]');

    const payload = {
      cover: {
        title: document.getElementById('cfgTitle').value,
        hook: document.getElementById('cfgHook').value,
      },
      bad_chat: {
        messages: badMsgs,
        header_name: document.getElementById('cfgHeader').value,
        badge: '错误示范',
      },
      concept: {
        title: document.getElementById('cfgConceptTitle').value,
        description: document.getElementById('cfgConceptDesc').value,
        example_bad: document.getElementById('cfgBadExample').value,
        example_good: document.getElementById('cfgGoodExample').value,
      },
      good_chat: {
        messages: goodMsgs,
        header_name: document.getElementById('cfgHeader').value,
        badge: '正确示范',
      },
      takeaways: {
        takeaways: document.getElementById('cfgTakeaways').value.split('\n').filter(s => s.trim()),
        cta: '收藏 + 转发给需要的人',
      },
    };

    const resp = await fetch('/api/generate', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload),
    });

    if (resp.ok) {
      const blob = await resp.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'NVC图文.zip';
      a.click();
      toast('下载完成！解压后直接发小红书/抖音');
    } else {
      const err = await resp.json();
      toast('生成失败: ' + (err.error || '未知错误'));
    }
  } catch(e) {
    toast('生成出错: ' + e.message);
  }

  btn.disabled = false;
  btn.textContent = '下载全部图文 (ZIP)';
}

// ═══════════ Preview ═══════════
async function previewAll() {
  const list = document.getElementById('previewList');
  list.innerHTML = '<div style="text-align:center;padding:20px;color:#999;width:100%">加载中...</div>';

  const types = ['cover', 'bad_chat', 'concept', 'good_chat', 'takeaways'];
  const labels = ['封面', '错误对话', '概念卡', '正确对话', '要点总结'];
  let html = '';

  for (let i = 0; i < types.length; i++) {
    try {
      const payload = buildPayload(types[i]);
      const resp = await fetch('/api/preview', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(payload),
      });
      const data = await resp.json();
      if (data.image) {
        html += '<div class="preview-card"><img src="data:image/png;base64,' + data.image + '"><div class="label">' + labels[i] + '</div></div>';
      }
    } catch(e) {}
  }
  list.innerHTML = html || '<div style="text-align:center;color:#999;width:100%">预览加载失败</div>';
}

function buildPayload(type) {
  if (type === 'cover') {
    return {
      type: 'cover',
      title: document.getElementById('cfgTitle').value || '测试标题',
      hook: document.getElementById('cfgHook').value || '测试\n文字',
    };
  }
  if (type === 'bad_chat') {
    let msgs = [];
    try { msgs = JSON.parse(document.getElementById('cfgBad').value || '[]'); } catch(e) {}
    return {
      type: 'bad_chat',
      messages: msgs,
      header_name: document.getElementById('cfgHeader').value || '聊天',
      badge: '错误示范',
    };
  }
  if (type === 'concept') {
    return {
      type: 'concept',
      title: document.getElementById('cfgConceptTitle').value || '测试',
      description: document.getElementById('cfgConceptDesc').value || '',
      example_bad: document.getElementById('cfgBadExample').value || '',
      example_good: document.getElementById('cfgGoodExample').value || '',
    };
  }
  if (type === 'good_chat') {
    let msgs = [];
    try { msgs = JSON.parse(document.getElementById('cfgGood').value || '[]'); } catch(e) {}
    return {
      type: 'good_chat',
      messages: msgs,
      header_name: document.getElementById('cfgHeader').value || '聊天',
      badge: '正确示范',
    };
  }
  if (type === 'takeaways') {
    const items = document.getElementById('cfgTakeaways').value.split('\n').filter(s => s.trim());
    return { type: 'takeaways', takeaways: items.length ? items : ['测试要点'], cta: '收藏 + 转发给需要的人' };
  }
  return {};
}

// ═══════════ Settings ═══════════
function saveSettings() {
  const key = document.getElementById('apiKey').value.trim();
  localStorage.setItem('nvc_api_key', key);
  toast('API Key 已保存');
}

// ═══════════ Utils ═══════════
function toast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.style.display = 'block';
  clearTimeout(t._timeout);
  t._timeout = setTimeout(() => t.style.display = 'none', 2500);
}
</script>
</body>
</html>"""


@app.route("/")
def index():
    return render_template_string(HTML)


if __name__ == "__main__":
    print("\n📱 NVC 图文 · 手机版工具")
    print("   手机浏览器访问: http://<你的IP>:5000")
    print("   本地访问: http://localhost:5000\n")
    app.run(host="0.0.0.0", port=5000, debug=False)
