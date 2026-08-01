import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

# ==========================================
# 1. 页面基础设置
# ==========================================
st.set_page_config(page_title="博途好物 ERP | 旗舰版", page_icon="✨", layout="wide", initial_sidebar_state="expanded")

# ==========================================
# 2. SaaS 旗舰版 UI CSS (【最安全修复版】绝对不遮挡左侧按钮)
# ==========================================
premium_ui = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    .stApp { background-color: #f8fafc; font-family: 'Inter', -apple-system, sans-serif; }
    
    /* 1. 让系统默认的顶栏变透明，这样它就不会是一条白带，但里面的按钮依然存活 */
    header[data-testid="stHeader"] { background: transparent !important; }
    
    /* 2. 精准“狙击”右上角的工具栏 (GitHub图标等)，绝不误伤左边！ */
    [data-testid="stToolbar"] { display: none !important; }
    
    /* 3. 彻底抹除右下角水印 */
    [class*="viewerBadge"] { display: none !important; }
    footer { display: none !important; }

    /* 4. 蓝底横幅恢复正常间距，往下挪一点，给左上角的按钮让出生命空间！ */
    .premium-header {
        margin-top: 15px; 
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        padding: 24px 40px; border-radius: 16px; margin-bottom: 2rem; position: relative; 
        box-shadow: 0 10px 20px -5px rgba(0, 0, 0, 0.15); display: flex; justify-content: space-between; align-items: center;
    }
    .premium-header::before { content: ''; position: absolute; left: 0; top: 0; height: 100%; width: 5px; background: #3b82f6; }
    .header-left h1 { color: #ffffff !important; font-size: 26px !important; margin: 0; letter-spacing: 1px;}
    .header-left p { color: #94a3b8 !important; font-size: 14px; margin-top: 6px; font-weight: 400; }
    
    .header-right { display: flex; gap: 16px; align-items: center; }
    .tool-icon { background: rgba(255, 255, 255, 0.08); padding: 8px 16px; border-radius: 8px; color: #e2e8f0; font-size: 14px; font-weight: 500; border: 1px solid rgba(255, 255, 255, 0.1); cursor: pointer; transition: all 0.2s;}
    .tool-icon:hover { background: rgba(255, 255, 255, 0.2); transform: translateY(-1px); }
    .avatar { background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%); color: white; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 16px; box-shadow: 0 0 0 3px rgba(59,130,246,0.3); }

    div[data-testid="metric-container"] { background: #ffffff; border: 1px solid #e2e8f0; padding: 20px; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); transition: all 0.2s; }
    div[data-testid="metric-container"]:hover { transform: translateY(-4px); box-shadow: 0 12px 20px -5px rgba(0,0,0,0.08); border-color: #cbd5e1; }
    div[data-testid="stMetricValue"] { color: #0f172a !important; font-size: 32px !important; font-weight: 800 !important; }
    
    [data-testid="stSidebar"] { background-color: #ffffff !important; border-right: 1px solid #f1f5f9; box-shadow: 2px 0 15px rgba(0,0,0,0.03); }
    .login-wrapper { background: white; padding: 40px; border-radius: 16px; box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1); border: 1px solid #f1f5f9; margin-top: 50px; }
</style>
"""
st.markdown(premium_ui, unsafe_allow_html=True)

# ==========================================
# 3. 核心机制：员工数据库与令牌动态验证
# ==========================================
if 'db_users' not in st.session_state:
    st.session_state.db_users = pd.DataFrame({
        "登录账号": ["admin", "staff01"],
        "登录密码": ["botu888", "123456"],
        "员工姓名": ["系统管理员", "运营专员A"],
        "权限角色": ["Admin", "Staff"] 
    })

if 'logged_in' not in st.session_state:
    token = st.query_params.get("token")
    if token:
        users_df = st.session_state.db_users
        match = users_df[users_df['登录账号'] == token]
        if not match.empty:
            st.session_state.logged_in = True
            st.session_state.current_user = match.iloc[0].to_dict()
        else:
            st.session_state.logged_in = False
    else:
        st.session_state.logged_in = False

if 'db_inventory' not in st.session_state:
    st.session_state.db_inventory = pd.DataFrame({"SKU": ["BT-A001", "BT-A002"], "商品名称": ["便携式露营灯", "户外折叠椅"], "实际库存": [120, 15], "在途库存": [200, 0]})
if 'db_orders' not in st.session_state:
    st.session_state.db_orders = pd.DataFrame({"订单号": ["AMZ-1001", "AMZ-1002"], "平台": ["Amazon US", "Shopify"], "状态": ["待发货", "已完成"], "SKU": ["BT-A001", "BT-A002"]})

# ==========================================
# 4. 登录页面
# ==========================================
if not st.session_state.logged_in:
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown("<div class='login-wrapper'>", unsafe_allow_html=True)
        st.markdown("<h2 style='text-align: center; color: #0f172a; margin-bottom: 30px;'>博途好物中枢系统</h2>", unsafe_allow_html=True)
        with st.form("login_form"):
            username = st.text_input("工号 / 邮箱", placeholder="如: admin")
            password = st.text_input("访问秘钥", type="password", placeholder="如: botu888")
            st.markdown("<br>", unsafe_allow_html=True)
            submit_button = st.form_submit_button("安全验证", use_container_width=True)
            
            if submit_button:
                users_df = st.session_state.db_users
                match = users_df[(users_df['登录账号'] == username) & (users_df['登录密码'] == password)]
                if not match.empty:
                    st.session_state.logged_in = True
                    st.session_state.current_user = match.iloc[0].to_dict()
                    st.query_params["token"] = username 
                    st.rerun() 
                else:
                    st.error("⚠️ 账号或密码错误，请联系管理员。")
        st.markdown("</div>", unsafe_allow_html=True)

# ==========================================
# 5. ERP 核心主界面
# ==========================================
else:
    user = st.session_state.current_user 
    avatar_char = user['员工姓名'][0] 

    st.markdown(f"""
    <div class="premium-header">
        <div class="header-left">
            <h1>✨ 惠州博途好物贸易有限公司</h1>
            <p>Global ERP System | 当前在线：{user['员工姓名']} ({user['权限角色']})</p >
        </div>
        <div class="header-right">
            <div class="tool-icon">🔔 未处理 (3)</div>
            <div class="avatar" title="{user['员工姓名']}">{avatar_char}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.sidebar.markdown("<h3 style='padding-top:10px; padding-bottom:10px;'>功能导航</h3>", unsafe_allow_html=True)
    menu = st.sidebar.radio("", ["📊 商业大盘 (Dashboard)", "🛒 履约与订单", "📦 智能仓储", "⚙️ 系统与账号管理"])
    
    st.sidebar.markdown("<br><br><br>", unsafe_allow_html=True)
    if st.sidebar.button("🚪 安全退出系统", use_container_width=True):
        st.session_state.logged_in = False
        if "token" in st.query_params:
            del st.query_params["token"]
        st.rerun()

    # --- 模块内容区 ---
    if menu == "📊 商业大盘 (Dashboard)":
        st.markdown("### 实时业务流")
        col1, col2, col3, col4 = st.columns(4)
        with col1: st.metric(label="今日总订单量", value="328", delta="↑ 12%")
        with col2: st.metric(label="今日营收 ($)", value="14,250", delta="↑ $1,200")
        with col3: st.metric(label="待履约包裹", value="45", delta="需加急", delta_color="inverse")
        with col4: st.metric(label="高危断货 SKU", value="3", delta="紧急补货", delta_color="inverse")
        
        st.markdown("<br>", unsafe_allow_html=True)
        row2_col1, row2_col2 = st.columns([2.5, 1])
        with row2_col1:
            st.markdown("#### 📈 近 7 日营收趋势")
            chart_data = pd.DataFrame(np.random.randn(7, 3) * 1000 + 5000, columns=['北美站 (US)', '欧洲站 (UK)', '独立站'], index=(pd.date_range(end=datetime.today(), periods=7)).strftime('%m-%d'))
            st.line_chart(chart_data)
        with row2_col2:
            st.markdown("#### 🔔 系统警报中心")
            st.error("🚨 **高危预警：SKU [BT-A002]** \n\n 实际库存(15)已跌破安全阈值(30)，请立即补货！")
            st.warning("⚠️ **物流延误：PO-202607** \n\n 盐田港塞港，预计入库时间推迟 48 小时。")
            st.success("✅ **财务通知** \n\n 上月(7月)跨境业务纯利润结算单已自动生成。")
        
    elif menu == "🛒 履约与订单":
        st.markdown("### 订单履约中心")
        st.dataframe(st.session_state.db_orders, use_container_width=True, height=350)

    elif menu == "📦 智能仓储":
        st.markdown("### 实时库存快照 (支持直接双击修改)")
        st.session_state.db_inventory = st.data_editor(
            st.session_state.db_inventory, 
            use_container_width=True, 
            num_rows="dynamic",
            height=350
        )

    elif menu == "⚙️ 系统与账号管理":
        if user['权限角色'] == 'Admin':
            st.markdown("### 👥 员工与子账号管理 (超级管理员模式)")
            st.info("💡 提示：您可以直接在下方表格中 **双击修改密码**，或者滑到最底部 **点击加号添加新员工**。")
            st.session_state.db_users = st.data_editor(
                st.session_state.db_users, 
                use_container_width=True, 
                num_rows="dynamic",
                height=300
            )
            if st.button("💾 保存账号设置"):
                st.success("账号权限配置已生效！新添加的员工现在可以登录了。")
        else:
            st.error("🔒 权限拦截：您当前的身份是普通员工，无法访问系统设置模块。")
