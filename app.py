import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# ==========================================
# 1. 页面基础设置 (商务 SaaS 风格)
# ==========================================
st.set_page_config(page_title="博途好物 ERP | 跨平台管理系统", page_icon="🌍", layout="wide", initial_sidebar_state="expanded")

# 自定义 CSS 打造类似“店小秘”的清爽商务 UI
saas_style = """
<style>
    /* 整体背景与字体 */
    .stApp { background-color: #f4f6f9; color: #333333; font-family: 'Helvetica Neue', Arial, sans-serif; }
    
    /* 顶部公司名称栏 */
    .top-header { background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%); color: white; padding: 15px 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
    .top-header h1 { margin: 0; font-size: 24px; font-weight: 600; color: white !important;}
    .top-header p { margin: 5px 0 0 0; font-size: 14px; opacity: 0.8; }
    
    /* 数据卡片样式 */
    div[data-testid="metric-container"] { background-color: white; border: 1px solid #e0e6ed; padding: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    div[data-testid="metric-container"] label { color: #6c757d !important; font-size: 14px !important; font-weight: 500 !important; }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] { color: #2c3e50 !important; font-size: 28px !important; font-weight: 700 !important; }
    
    /* 侧边栏样式 */
    [data-testid="stSidebar"] { background-color: #ffffff; border-right: 1px solid #eaedf1; }
    
    /* 模块标题 */
    h2, h3 { color: #2c3e50 !important; font-weight: 600; }
</style>
"""
st.markdown(saas_style, unsafe_allow_html=True)

# ==========================================
# 2. 模拟系统数据库 (中枢神经)
# ==========================================
# 这里存放全局数据，所有模块都在这里读取和修改数据，实现“互通”
if 'db_inventory' not in st.session_state:
    st.session_state.db_inventory = pd.DataFrame({
        "SKU": ["BT-A001", "BT-A002"], "商品名称": ["便携式露营灯", "户外折叠椅"],
        "实际库存": [120, 15], "在途库存": [200, 0], "采购价": [25.0, 45.0]
    })
if 'db_orders' not in st.session_state:
    st.session_state.db_orders = pd.DataFrame({
        "订单号": ["AMZ-1001", "AMZ-1002"], "状态": ["待发货", "已完成"],
        "SKU": ["BT-A001", "BT-A002"], "数量": [2, 1], "总金额($)": [79.9, 59.9]
    })

# ==========================================
# 3. 顶部全局导航头
# ==========================================
st.markdown("""
<div class="top-header">
    <h1>🌍 惠州博途好物贸易有限公司 - 全球业务管理 ERP</h1>
    <p>多平台互联 | 智能仓储 | 业财一体化数据中枢 (当前账号: 管理员)</p >
</div>
""", unsafe_allow_html=True)

# ==========================================
# 4. 左侧侧边栏导航 (路由)
# ==========================================
st.sidebar.image("https://img.icons8.com/color/96/000000/amazon.png", width=60) # 假装有个Logo
st.sidebar.title("📋 业务菜单")
# 这里是系统的骨架，决定了有哪些模块
menu = st.sidebar.radio("请选择工作模块：", [
    "🏠 首页工作台 (Dashboard)", 
    "🛒 订单处理模块", 
    "📦 采购与库存", 
    "💰 财务与利润分析",
    "⚙️ 系统与API设置"
])

st.sidebar.divider()
st.sidebar.caption("技术支持：博途好物 IT 部门\n系统版本：v3.0.1 旗舰版")

# ==========================================
# 5. 各个功能模块的具体实现
# ==========================================

if menu == "🏠 首页工作台 (Dashboard)":
    st.markdown("### 📊 今日业务概览 (数据实时更新)")
    
    # --- 核心指标区 (四个卡片) ---
    col1, col2, col3, col4 = st.columns(4)
    with col1: st.metric(label="今日总订单量 (单)", value="328", delta="↑ 12% 较昨日")
    with col2: st.metric(label="今日预估销售额 ($)", value="14,250.00", delta="↑ $1,200")
    with col3: st.metric(label="待处理发货单", value="45", delta="需今日发出", delta_color="inverse")
    with col4: st.metric(label="库存告警 SKU", value="3", delta="严重断货风险", delta_color="inverse")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # --- 图表与待办事项区 ---
    row2_col1, row2_col2 = st.columns([2, 1]) # 左边宽，右边窄
    
    with row2_col1:
        st.markdown("#### 📈 近 7 日各店铺销售趋势 (模拟)")
        # 生成图表假数据
        chart_data = pd.DataFrame(
            np.random.randn(7, 3) * 1000 + 5000, 
            columns=['北美站 (US)', '欧洲站 (UK)', '独立站'],
            index=(pd.date_range(end=datetime.today(), periods=7)).strftime('%m-%d')
        )
        st.line_chart(chart_data)
        
    with row2_col2:
        st.markdown("#### 🔔 紧急待办事项")
        st.info("✉️ **买家消息**：有 5 条亚马逊买家站内信即将超时 (24h)，请及时回复。")
        st.error("🚨 **库存预警**：SKU [BT-A002] 实际库存仅剩 15 件，低于安全库存！")
        st.warning("⚠️ **采购异常**：单号 PO-202607 预计昨天到货，目前仍在途中。")
        st.success("🔄 **系统通知**：昨日财务利润报表已自动生成完毕。")

        st.markdown("#### 🚀 快捷入口")
        st.button("➕ 创建手动订单", use_container_width=True)
        st.button("📦 一键同步亚马逊库存", use_container_width=True)


elif menu == "🛒 订单处理模块":
    st.markdown("### 🛒 订单履约中心")
    st.caption(">> 此处展示从各个平台同步下来的订单，处理打单发货。")
    
    # 选项卡功能
    tab1, tab2, tab3 = st.tabs(["⏳ 待发货 (45)", "🚚 已发货 (120)", "❌ 异常订单 (2)"])
    with tab1:
        st.dataframe(st.session_state.db_orders[st.session_state.db_orders["状态"] == "待发货"], use_container_width=True)
        if st.button("✔️ 批量标记为已发货并扣减库存"):
            st.success("操作成功！相关 SKU 的库存已联动扣减。")
            # 真实开发中，这里会写一段代码去修改 db_inventory 的数据


elif menu == "📦 采购与库存":
    st.markdown("### 📦 智能仓储与采购预警")
    
    st.markdown("#### 当前库存总览")
    st.dataframe(st.session_state.db_inventory, use_container_width=True)
    
    st.markdown("#### 采购入库操作")
    with st.form("purchase_form"):
        col_a, col_b = st.columns(2)
        with col_a:
            sku = st.selectbox("选择到货 SKU", st.session_state.db_inventory["SKU"].tolist())
        with col_b:
            qty = st.number_input("入库数量", min_value=1)
        if st.form_submit_button("入库并记入财务账单"):
            st.success(f"已将 {qty} 件 {sku} 填入实际库存。并向财务模块发送了扣款凭证。")


elif menu == "💰 财务与利润分析":
    st.markdown("### 💰 业财一体化分析")
    st.write("此处将自动拉取订单模块的收入，减去库存模块的采购成本，再加上亚马逊的广告费、物流费，计算出最终的【纯利润】。")
    st.image("https://img.icons8.com/color/96/000000/accounting.png", width=80)
    st.info("研发中：对接真实 API 后，此处将显示精算级别的 SKU 利润表。")

elif menu == "⚙️ 系统与API设置":
    st.markdown("### ⚙️ 店铺授权与系统配置")
    st.write("在这里填入亚马逊等平台的密钥，打通数据。")
    st.text_input("Amazon SP-API Client ID")
    st.text_input("Amazon SP-API Client Secret")
    st.button("保存并测试连接")