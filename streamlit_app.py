from html import escape

import streamlit as st

from app.answer import answer
from app.embedding import ROOT
from app.metadata import read_rows
from app.sync import sync
from app.vector_store import VectorStore

st.set_page_config(page_title="毕业实习问答助手", page_icon="📚", layout="wide",
                   initial_sidebar_state="expanded")
st.html("""
<style>
[data-testid="stHeader"] {background:transparent}
[data-testid="stMainBlockContainer"] {max-width:1000px;padding:3.4rem 3.6rem 2rem}
[data-testid="stSidebar"] {background:#eef5f3}
[data-testid="stSidebarContent"] {padding-top:1rem}
[data-testid="stSidebar"] button {justify-content:flex-start}
[data-testid="stSidebar"] button p {font-size:15px}
[data-testid="stChatMessage"] {padding:.85rem 1.1rem;background:#f3f7f6;border-radius:14px}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {background:#fff;border:1px solid #dbe7e5}
[data-testid="stChatInput"] {border:1px solid #a9cbc3;border-radius:16px}
[data-testid="stBottomBlockContainer"] {max-width:1000px;padding:1rem 3.6rem 1.6rem}
.brand {font-size:21px;font-weight:700;color:#125b53;letter-spacing:1px}
.brand span {background:#11786c;color:white;padding:7px 10px;border-radius:10px;margin-right:10px}
.kicker {font-size:14px;letter-spacing:1px;font-weight:600;color:#11786c}
h1 {letter-spacing:-1px;font-weight:700}
.guide {font-size:17px;line-height:1.8;color:#536c70}
[data-testid="stMain"] button[kind="secondary"] {border:1px solid #d5e6e3;border-radius:12px;
   background:#f5f9f8;min-height:62px;justify-content:flex-start;padding:12px 18px}
[data-testid="stMain"] button[kind="secondary"]:hover {border-color:#11786c}
[data-testid="stMain"] button[kind="secondary"] p {font-size:16px}
table.records {border-collapse:collapse;width:100%;font-size:15px;line-height:1.5}
.records th,.records td {border-bottom:1px solid #dce7e5;padding:10px;text-align:left}
.records th {background:#eaf4f1;color:#105c52}
.records tr:nth-child(odd) {background:#f7faf9}
@media(max-width:700px) {
 [data-testid="stMainBlockContainer"],[data-testid="stBottomBlockContainer"] {padding-left:1rem;padding-right:1rem}
}
</style>
""")


@st.cache_resource
def get_store():
    vs = VectorStore(ROOT / "chroma_db")
    if not vs.count():
        sync(vs)
    return vs


def show_metadata(vs):
    rows = read_rows(vs)
    st.title("embedding_metadata")
    st.caption(f"chroma_db / chroma.sqlite3   ·   {vs.collection.name}   ·   "
               f"{vs.count()} 条文档   ·   {len(rows)} 条元数据记录")
    st.code("SELECT * FROM embedding_metadata WHERE key <> 'chroma:document' ORDER BY id, key", language="sql")
    page = st.number_input("页码", min_value=1, max_value=max(1, (len(rows) + 9) // 10), step=1)
    start = (page - 1) * 10
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(str(v))}</td>" for v in row) + "</tr>"
        for row in rows[start:start + 10]
    )
    st.html('<table class="records"><thead><tr><th>id</th><th>embedding_id</th>'
            '<th>key</th><th>value</th></tr></thead><tbody>' + body + '</tbody></table>')


def show_message(message):
    with st.chat_message(message["role"]):
        st.write(message["text"])
        for hit in message.get("sources", []):
            meta = hit["metadata"]
            label = f'来源　{meta["section"]} · {hit["id"]} · 距离 {hit["distance"]:.3f}'
            with st.expander(label):
                st.write(hit["text"])
                st.caption(f'{meta["file"]} 第 {meta["line"]} 行')


def chat(vs):
    st.html('<div class="kicker">河北地质大学　/　信息工程学院</div>')
    question = None
    if not st.session_state.messages:
        st.title("毕业实习问答助手")
        st.html('<p class="guide">从实习资料中查找提交要求、报告格式和记录表填写规则。'
                '每次回答都可以展开查看原文。</p>')
        st.subheader("常见问题")
        options = [
            "毕业实习一共要交哪些材料？",
            "实习报告至少要写多少字、配几张图？",
            "项目运行录屏要录什么？",
            "AI 使用记录从第几行开始填？",
        ]
        columns = st.columns(2)
        for i, item in enumerate(options):
            if columns[i % 2].button(item, width="stretch"):
                question = item
    else:
        st.title("实习咨询")
        for message in st.session_state.messages:
            show_message(message)
    question = st.chat_input("输入你的实习问题", max_chars=400) or question
    if question and question.strip():
        question = question.strip()
        user = {"role": "user", "text": question}
        show_message(user)
        with st.spinner("正在检索资料并生成回答…"):
            text, sources = answer(vs, question)
        st.session_state.messages.extend(
            [user, {"role": "assistant", "text": text, "sources": sources}]
        )
        st.rerun()


vs = get_store()
st.session_state.setdefault("messages", [])
with st.sidebar:
    st.html('<div class="brand"><span>实</span>实习服务台</div>')
    st.write("")
    page = st.radio("功能", ["智能客服", "向量库数据"], label_visibility="collapsed")
    if st.button("新建对话", width="stretch"):
        st.session_state.messages = []
        st.rerun()
    st.divider()
    st.markdown(f"**知识库 · {vs.count()} 条问答**")
    for name in ["学生交付清单", "毕业实习报告模板", "项目实训 AI 使用记录表", "项目路演 PPT 模板"]:
        st.caption("▤　" + name)
    st.divider()
    st.caption("中文检索　BGE-small-zh-v1.5")
    st.caption("本地生成　Qwen2.5-1.5B-Instruct")
    st.caption("向量存储　ChromaDB")

if page == "智能客服":
    chat(vs)
else:
    show_metadata(vs)
