"""
Ribat Bot — Admin Analytics Dashboard
رفيق بوت — لوحة تحكم المسؤول
Run with: streamlit run ribat_dashboard.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
from datetime import datetime, timedelta
import json

# ── Config ─────────────────────────────────────
API_BASE = "https://ribatbackend-production.up.railway.app"

st.set_page_config(
    page_title="Ribat Admin Dashboard",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────
st.markdown("""
<style>
    /* Base theme */
    .stApp { background-color: #0F172A; color: #F8FAFC; }
    section[data-testid="stSidebar"] { background-color: #1E293B; }
    section[data-testid="stSidebar"] * { color: #F8FAFC !important; }

    /* Metric cards */
    .metric-card {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 20px 24px;
        text-align: center;
        transition: border-color .2s;
    }
    .metric-card:hover { border-color: #0D9488; }
    .metric-value { font-size: 2.2rem; font-weight: 700; color: #0D9488; line-height: 1; }
    .metric-label { font-size: .85rem; color: #94A3B8; margin-top: 6px; }
    .metric-delta-pos { font-size: .8rem; color: #10B981; }
    .metric-delta-neg { font-size: .8rem; color: #F43F5E; }

    /* Section headers */
    .section-header {
        font-size: 1.1rem; font-weight: 600;
        color: #CBD5E1; border-bottom: 1px solid #334155;
        padding-bottom: 8px; margin: 24px 0 16px;
    }

    /* Status badges */
    .badge-green  { background:#064E3B; color:#6EE7B7; padding:2px 10px; border-radius:99px; font-size:.75rem; }
    .badge-red    { background:#4C0519; color:#FCA5A5; padding:2px 10px; border-radius:99px; font-size:.75rem; }
    .badge-yellow { background:#422006; color:#FCD34D; padding:2px 10px; border-radius:99px; font-size:.75rem; }

    /* Tables */
    .stDataFrame { border-radius: 10px; overflow: hidden; }
    div[data-testid="stDataFrameResizable"] { border: 1px solid #334155; border-radius: 10px; }

    /* Charts */
    .js-plotly-plot .plotly { background: transparent !important; }

    /* Hide streamlit branding */
    #MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="#1E293B",
    font=dict(color="#CBD5E1", size=12),
    xaxis=dict(gridcolor="#334155", zerolinecolor="#334155"),
    yaxis=dict(gridcolor="#334155", zerolinecolor="#334155"),
    margin=dict(l=20, r=20, t=40, b=20),
)

# ── API helpers ────────────────────────────────
@st.cache_data(ttl=60)
def fetch_analytics_summary():
    try:
        r = requests.get(f"{API_BASE}/analytics/summary", timeout=10)
        return r.json() if r.ok else {}
    except Exception:
        return {}

@st.cache_data(ttl=60)
def fetch_user_analytics(user_id: str):
    try:
        r = requests.get(f"{API_BASE}/analytics/user/{user_id}", timeout=10)
        return r.json() if r.ok else {}
    except Exception:
        return {}

@st.cache_data(ttl=60)
def fetch_specialists():
    try:
        r = requests.get(f"{API_BASE}/specialists", timeout=10)
        return r.json() if r.ok else []
    except Exception:
        return []

@st.cache_data(ttl=60)
def fetch_appointments(user_id: str = ""):
    try:
        uid = user_id.strip() or "all"
        r = requests.get(f"{API_BASE}/appointments/{uid}", timeout=10)
        return r.json() if r.ok else []
    except Exception:
        return []

@st.cache_data(ttl=60)
def fetch_kb_topics():
    try:
        r = requests.get(f"{API_BASE}/kb/topics", timeout=10)
        return r.json() if r.ok else []
    except Exception:
        return []

@st.cache_data(ttl=120)
def fetch_daily_tips(user_id: str):
    try:
        r = requests.get(f"{API_BASE}/daily-tip/{user_id}", timeout=10)
        return r.json() if r.ok else {}
    except Exception:
        return {}

def post_analytics_event(user_id, event_type, value=""):
    try:
        r = requests.post(f"{API_BASE}/analytics/event",
                          json={"user_id": user_id, "event_type": event_type, "value": value},
                          timeout=10)
        return r.ok
    except Exception:
        return False

# ── Sidebar ────────────────────────────────────
with st.sidebar:
    st.markdown("## 🌱 رفيق بوت")
    st.markdown("**لوحة تحكم المسؤول**")
    st.divider()

    page = st.radio(
        "القسم",
        ["📊 نظرة عامة", "👥 المستخدمين", "📅 الحجوزات", "📚 قاعدة المعرفة",
         "💬 الإشعارات", "⚙️ إعدادات"],
        label_visibility="collapsed"
    )

    st.divider()
    if st.button("🔄 تحديث البيانات"):
        st.cache_data.clear()
        st.rerun()

    st.caption(f"آخر تحديث: {datetime.now().strftime('%H:%M:%S')}")
    st.caption(f"API: `{API_BASE}`")

# ══════════════════════════════════════════════
# PAGE: نظرة عامة
# ══════════════════════════════════════════════
if page == "📊 نظرة عامة":
    st.markdown("# 📊 نظرة عامة — Overview")
    st.caption("ملخص شامل لنشاط التطبيق")

    summary = fetch_analytics_summary()
    specialists = fetch_specialists()
    kb_topics = fetch_kb_topics()

    events_by_type = summary.get("events_by_type", {})
    total_events   = sum(events_by_type.values()) if events_by_type else 0
    total_users    = summary.get("total_users", summary.get("unique_users", 0))
    total_sessions = events_by_type.get("open_app", events_by_type.get("session_start", 0))
    total_chats    = events_by_type.get("chat_message", events_by_type.get("start_chat", 0))
    total_bookings = events_by_type.get("book_appointment", events_by_type.get("complete_booking", 0))
    feedback_up    = events_by_type.get("feedback_up", 0)
    feedback_down  = events_by_type.get("feedback_down", 0)
    satisfaction   = round(feedback_up / (feedback_up + feedback_down) * 100, 1) if (feedback_up + feedback_down) > 0 else 0

    # KPI cards
    cols = st.columns(4)
    kpis = [
        ("👥", "المستخدمين", total_users, "مستخدم"),
        ("💬", "المحادثات", total_chats, "رسالة"),
        ("📅", "الحجوزات", total_bookings, "حجز"),
        ("⭐", "الرضا", f"{satisfaction}%", "من التقييمات"),
    ]
    for col, (icon, label, val, sub) in zip(cols, kpis):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size:1.6rem">{icon}</div>
                <div class="metric-value">{val}</div>
                <div class="metric-label">{label}</div>
                <div style="font-size:.75rem;color:#64748B">{sub}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown('<div class="section-header">توزيع الأحداث — Events Breakdown</div>',
                unsafe_allow_html=True)

    col_left, col_right = st.columns([3, 2])

    with col_left:
        if events_by_type:
            df_events = pd.DataFrame(
                {"النوع": list(events_by_type.keys()),
                 "العدد": list(events_by_type.values())}
            ).sort_values("العدد", ascending=True)

            fig = px.bar(df_events, x="العدد", y="النوع", orientation="h",
                         color="العدد", color_continuous_scale=["#0D9488", "#14B8A6", "#5EEAD4"],
                         title="الأحداث حسب النوع")
            fig.update_layout(**PLOTLY_LAYOUT, showlegend=False)
            fig.update_coloraxes(showscale=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("لا توجد بيانات أحداث بعد")

    with col_right:
        if feedback_up + feedback_down > 0:
            fig2 = go.Figure(go.Pie(
                labels=["👍 إيجابي", "👎 سلبي"],
                values=[feedback_up, feedback_down],
                hole=0.55,
                marker=dict(colors=["#0D9488", "#F43F5E"]),
                textfont=dict(color="white"),
            ))
            fig2.update_layout(**PLOTLY_LAYOUT, title="تقييمات البوت",
                               showlegend=True,
                               legend=dict(orientation="h", y=-0.1))
            fig2.add_annotation(text=f"{satisfaction}%", x=0.5, y=0.5,
                                font_size=24, font_color="#0D9488", showarrow=False)
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.markdown('<div class="metric-card" style="height:200px;display:flex;align-items:center;justify-content:center"><div><div style="font-size:2rem">⭐</div><div class="metric-label">لا يوجد تقييمات بعد</div></div></div>',
                        unsafe_allow_html=True)

    st.markdown('<div class="section-header">صحة النظام — System Health</div>',
                unsafe_allow_html=True)
    h_cols = st.columns(3)
    health_items = [
        ("📚 KB Topics", len(kb_topics), "موضوع", "#0D9488"),
        ("👨‍⚕️ Specialists", len(specialists), "متخصص", "#8B5CF6"),
        ("📈 Total Events", total_events, "حدث", "#F59E0B"),
    ]
    for col, (label, val, unit, color) in zip(h_cols, health_items):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value" style="color:{color}">{val}</div>
                <div class="metric-label">{label}</div>
                <div style="font-size:.75rem;color:#64748B">{unit}</div>
            </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════
# PAGE: المستخدمين
# ══════════════════════════════════════════════
elif page == "👥 المستخدمين":
    st.markdown("# 👥 تحليل المستخدمين")
    st.caption("استعرض نشاط أي مستخدم بالتفصيل")

    user_id = st.text_input("🔍 ادخل User ID", placeholder="مثال: user_001")

    if not user_id:
        st.info("👆 ادخل User ID عشان تشوف بياناته")

        summary = fetch_analytics_summary()
        top_users = summary.get("top_users", summary.get("users_by_events", {}))
        if top_users:
            st.markdown('<div class="section-header">أكثر المستخدمين نشاطاً</div>',
                        unsafe_allow_html=True)
            df_top = pd.DataFrame(
                {"User ID": list(top_users.keys()),
                 "عدد الأحداث": list(top_users.values())}
            ).sort_values("عدد الأحداث", ascending=False).head(20)
            fig = px.bar(df_top, x="User ID", y="عدد الأحداث",
                         color="عدد الأحداث",
                         color_continuous_scale=["#1E3A5F", "#0D9488"],
                         title="أكثر 20 مستخدم نشاطاً")
            fig.update_layout(**PLOTLY_LAYOUT)
            fig.update_coloraxes(showscale=False)
            st.plotly_chart(fig, use_container_width=True)
    else:
        data = fetch_user_analytics(user_id)
        if not data or data.get("detail"):
            st.error(f"❌ المستخدم '{user_id}' غير موجود أو لا توجد بيانات")
        else:
            events = data.get("events", data.get("recent_events", []))
            events_by_type = data.get("events_by_type", {})

            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f"""<div class="metric-card">
                    <div class="metric-value">{len(events)}</div>
                    <div class="metric-label">إجمالي الأحداث</div></div>""",
                    unsafe_allow_html=True)
            with col2:
                chat_count = events_by_type.get("chat_message", events_by_type.get("start_chat", 0))
                st.markdown(f"""<div class="metric-card">
                    <div class="metric-value">{chat_count}</div>
                    <div class="metric-label">المحادثات</div></div>""",
                    unsafe_allow_html=True)
            with col3:
                tips_data = fetch_daily_tips(user_id)
                tips_count = tips_data.get("total", 0)
                st.markdown(f"""<div class="metric-card">
                    <div class="metric-value">{tips_count}</div>
                    <div class="metric-label">النصائح المرسلة</div></div>""",
                    unsafe_allow_html=True)

            if events_by_type:
                st.markdown('<div class="section-header">الأحداث حسب النوع</div>',
                            unsafe_allow_html=True)
                df_evt = pd.DataFrame(
                    {"النوع": list(events_by_type.keys()),
                     "العدد": list(events_by_type.values())}
                )
                fig = px.pie(df_evt, names="النوع", values="العدد",
                             color_discrete_sequence=px.colors.sequential.Teal)
                fig.update_layout(**PLOTLY_LAYOUT)
                st.plotly_chart(fig, use_container_width=True)

            if events:
                st.markdown('<div class="section-header">آخر الأحداث</div>',
                            unsafe_allow_html=True)
                df_ev = pd.DataFrame(events)
                st.dataframe(df_ev, use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════
# PAGE: الحجوزات
# ══════════════════════════════════════════════
elif page == "📅 الحجوزات":
    st.markdown("# 📅 الحجوزات والمتخصصين")

    specialists = fetch_specialists()

    st.markdown('<div class="section-header">المتخصصون المتاحون</div>',
                unsafe_allow_html=True)
    if specialists:
        df_sp = pd.DataFrame(specialists)
        display_cols = [c for c in ["name", "specialty", "rating", "price_egp", "topics"] if c in df_sp.columns]
        if display_cols:
            df_sp_display = df_sp[display_cols].copy()
            rename_map = {"name": "الاسم", "specialty": "التخصص",
                          "rating": "التقييم", "price_egp": "السعر (ج)", "topics": "المواضيع"}
            df_sp_display.rename(columns={k: v for k, v in rename_map.items() if k in df_sp_display}, inplace=True)
            st.dataframe(df_sp_display, use_container_width=True, hide_index=True)

        col_l, col_r = st.columns(2)
        with col_l:
            if "rating" in df_sp.columns and "name" in df_sp.columns:
                fig = px.bar(df_sp.sort_values("rating", ascending=False),
                             x="name", y="rating",
                             color="rating",
                             color_continuous_scale=["#0D9488", "#5EEAD4"],
                             title="تقييم المتخصصين")
                fig.update_layout(**PLOTLY_LAYOUT)
                fig.update_coloraxes(showscale=False)
                st.plotly_chart(fig, use_container_width=True)
        with col_r:
            if "price_egp" in df_sp.columns and "name" in df_sp.columns:
                fig2 = px.bar(df_sp.sort_values("price_egp"),
                              x="name", y="price_egp",
                              color="price_egp",
                              color_continuous_scale=["#1E3A5F", "#8B5CF6"],
                              title="أسعار المتخصصين (جنيه)")
                fig2.update_layout(**PLOTLY_LAYOUT)
                fig2.update_coloraxes(showscale=False)
                st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-header">حجوزات مستخدم</div>', unsafe_allow_html=True)
    appt_user = st.text_input("User ID لعرض حجوزاته", placeholder="user_001", key="appt_uid")
    if appt_user:
        appts = fetch_appointments(appt_user)
        if isinstance(appts, list) and appts:
            df_appts = pd.DataFrame(appts)
            if "status" in df_appts.columns:
                status_colors = {"pending": "🟡 معلق", "confirmed": "🟢 مؤكد",
                                 "cancelled": "🔴 ملغي", "completed": "✅ منتهي"}
                df_appts["الحالة"] = df_appts["status"].map(lambda x: status_colors.get(x, x))
            st.dataframe(df_appts, use_container_width=True, hide_index=True)
        else:
            st.info("لا توجد حجوزات لهذا المستخدم")

# ══════════════════════════════════════════════
# PAGE: قاعدة المعرفة
# ══════════════════════════════════════════════
elif page == "📚 قاعدة المعرفة":
    st.markdown("# 📚 قاعدة المعرفة — Knowledge Base")

    topics = fetch_kb_topics()
    if topics:
        st.markdown(f'<div class="section-header">المواضيع المتاحة ({len(topics)} موضوع)</div>',
                    unsafe_allow_html=True)
        cols = st.columns(4)
        for i, topic in enumerate(topics):
            with cols[i % 4]:
                st.markdown(f"""
                <div class="metric-card" style="padding:12px;margin-bottom:8px">
                    <div style="font-size:.9rem;color:#CBD5E1">📌 {topic}</div>
                </div>""", unsafe_allow_html=True)

    st.markdown('<div class="section-header">البحث في قاعدة المعرفة</div>', unsafe_allow_html=True)
    col_s1, col_s2, col_s3 = st.columns([2, 1, 1])
    with col_s1:
        search_q = st.text_input("🔍 كلمة البحث", placeholder="مثال: غضب، تركيز")
    with col_s2:
        selected_topic = st.selectbox("الموضوع", ["كل المواضيع"] + (topics if isinstance(topics, list) else []))
    with col_s3:
        child_age = st.number_input("سن الطفل", min_value=2, max_value=18, value=8)

    if search_q or selected_topic != "كل المواضيع":
        try:
            params = {"q": search_q}
            if selected_topic != "كل المواضيع":
                params["topic"] = selected_topic
            if child_age:
                params["child_age"] = child_age
            r = requests.get(f"{API_BASE}/kb/search", params=params, timeout=10)
            if r.ok:
                result = r.json()
                tips = result.get("tips", [])
                matched = result.get("matched", False)
                st.markdown(f"**النتائج:** {len(tips)} نصيحة | {'✅ تطابق مباشر' if matched else '🔄 نتائج افتراضية'}")
                for tip in tips:
                    with st.expander(f"💡 {tip.get('text', tip.get('tip', str(tip)))[:80]}..."):
                        st.write(tip.get("text", tip.get("tip", str(tip))))
                        meta_cols = st.columns(3)
                        with meta_cols[0]:
                            st.caption(f"الموضوع: {tip.get('topic', '-')}")
                        with meta_cols[1]:
                            st.caption(f"السن: {tip.get('age_min', '-')}–{tip.get('age_max', '-')}")
                        with meta_cols[2]:
                            st.caption(f"المصدر: {tip.get('source', '-')}")
        except Exception as e:
            st.error(f"خطأ في البحث: {e}")

# ══════════════════════════════════════════════
# PAGE: الإشعارات
# ══════════════════════════════════════════════
elif page == "💬 الإشعارات":
    st.markdown("# 💬 الإشعارات اليومية — Daily Tips")

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown('<div class="section-header">إرسال نصيحة يومية</div>', unsafe_allow_html=True)
        tip_user = st.text_input("User ID", placeholder="user_001", key="tip_uid")
        tip_text = st.text_area("النصيحة", placeholder="اكتب نصيحة تربوية هنا...", height=120)
        if st.button("📤 إرسال الإشعار", use_container_width=True):
            if tip_user and tip_text:
                with st.spinner("جاري الإرسال..."):
                    try:
                        r = requests.post(f"{API_BASE}/send-daily-tip",
                                          json={"user_id": tip_user, "tip": tip_text},
                                          timeout=15)
                        if r.ok:
                            res = r.json()
                            if res.get("notification_sent"):
                                st.success("✅ تم إرسال الإشعار بنجاح!")
                            else:
                                st.warning(f"⚠️ تم حفظ النصيحة لكن {res.get('warning', 'الإشعار لم يُرسل')}")
                        else:
                            err = r.json().get("detail", r.text)
                            st.error(f"❌ خطأ: {err}")
                    except Exception as e:
                        st.error(f"❌ {e}")
            else:
                st.warning("ادخل User ID والنصيحة")

    with col_b:
        st.markdown('<div class="section-header">تسجيل FCM Token</div>', unsafe_allow_html=True)
        reg_user = st.text_input("User ID", placeholder="user_001", key="reg_uid")
        reg_token = st.text_input("FCM Token", placeholder="device_token_here...")
        if st.button("💾 حفظ التوكن", use_container_width=True):
            if reg_user and reg_token:
                with st.spinner("جاري الحفظ..."):
                    try:
                        r = requests.post(f"{API_BASE}/register-token",
                                          json={"user_id": reg_user, "fcm_token": reg_token},
                                          timeout=10)
                        if r.ok:
                            st.success("✅ تم حفظ التوكن!")
                        else:
                            st.error(f"❌ {r.json().get('detail', r.text)}")
                    except Exception as e:
                        st.error(f"❌ {e}")
            else:
                st.warning("ادخل User ID و FCM Token")

    st.markdown('<div class="section-header">عرض النصائح المرسلة</div>', unsafe_allow_html=True)
    tips_uid = st.text_input("User ID لعرض نصائحه", placeholder="user_001", key="tips_view_uid")
    if tips_uid:
        tips_data = fetch_daily_tips(tips_uid)
        if tips_data.get("detail"):
            st.error(f"❌ {tips_data['detail']}")
        elif tips_data.get("tips"):
            tips_list = tips_data["tips"]
            st.markdown(f"**إجمالي النصائح:** {tips_data.get('total', len(tips_list))}")
            for t in tips_list:
                with st.expander(f"💡 {str(t.get('tip', ''))[:70]}...  |  🕒 {t.get('created_at', '')[:16]}"):
                    st.write(t.get("tip", ""))
        else:
            st.info("لا توجد نصائح مرسلة لهذا المستخدم بعد")

# ══════════════════════════════════════════════
# PAGE: إعدادات
# ══════════════════════════════════════════════
elif page == "⚙️ إعدادات":
    st.markdown("# ⚙️ إعدادات — Settings")

    st.markdown('<div class="section-header">حالة الـ API</div>', unsafe_allow_html=True)
    endpoints_to_check = [
        ("/analytics/summary", "Analytics"),
        ("/specialists", "Specialists"),
        ("/kb/topics", "Knowledge Base"),
    ]
    check_cols = st.columns(len(endpoints_to_check))
    for col, (endpoint, label) in zip(check_cols, endpoints_to_check):
        with col:
            try:
                r = requests.get(f"{API_BASE}{endpoint}", timeout=5)
                status = "🟢 Online" if r.ok else f"🔴 Error {r.status_code}"
                badge_class = "badge-green" if r.ok else "badge-red"
                latency = r.elapsed.total_seconds() * 1000
            except Exception:
                status = "🔴 Offline"
                badge_class = "badge-red"
                latency = 0
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size:.9rem;color:#CBD5E1">{label}</div>
                <span class="{badge_class}">{status}</span>
                <div style="font-size:.75rem;color:#64748B;margin-top:6px">{latency:.0f}ms</div>
            </div>""", unsafe_allow_html=True)

    st.markdown('<div class="section-header">إرسال حدث تجريبي</div>', unsafe_allow_html=True)
    test_col1, test_col2, test_col3 = st.columns(3)
    with test_col1:
        test_uid = st.text_input("User ID", value="admin_test")
    with test_col2:
        test_event = st.selectbox("نوع الحدث",
                                  ["open_app", "start_chat", "view_specialist",
                                   "complete_booking", "feedback_up", "feedback_down"])
    with test_col3:
        test_val = st.text_input("Value (اختياري)", value="")

    if st.button("🚀 إرسال الحدث"):
        if post_analytics_event(test_uid, test_event, test_val):
            st.success("✅ تم إرسال الحدث بنجاح!")
            st.cache_data.clear()
        else:
            st.error("❌ فشل في إرسال الحدث")

    st.markdown('<div class="section-header">معلومات النظام</div>', unsafe_allow_html=True)
    info_data = {
        "API Base URL": API_BASE,
        "Cache TTL": "60 ثانية",
        "Dashboard Version": "1.0.0",
        "Built with": "Streamlit + Plotly + Pandas",
    }
    for k, v in info_data.items():
        st.markdown(f"**{k}:** `{v}`")
