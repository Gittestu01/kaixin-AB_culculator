"""
AB测试样本量计算器 - Streamlit应用
科学计算实验所需样本量，助力数据驱动决策
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from SampleCalculator import SampleSizeCalculator
import math

# 页面配置
st.set_page_config(
    page_title="AB测试样本量计算器",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        border-bottom: 2px solid #e2e8f0;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        font-size: 2.5rem;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 0.5rem;
    }
    .main-header p {
        color: #475569;
        font-size: 1.1rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #2563eb;
        color: white;
        font-weight: 600;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        border: none;
    }
    .stButton>button:hover {
        background-color: #1d4ed8;
    }
    .info-box {
        padding: 1rem;
        background-color: #f8fafc;
        border-radius: 8px;
        border-left: 4px solid #2563eb;
        margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# 标题区域
st.markdown("""
<div class="main-header">
    <h1>AB测试样本量计算器</h1>
    <p>科学计算实验所需样本量，助力数据驱动决策</p>
</div>
""", unsafe_allow_html=True)

# 初始化session state
if 'results' not in st.session_state:
    st.session_state.results = None
if 'uploaded_data' not in st.session_state:
    st.session_state.uploaded_data = None
if 'baseline_value' not in st.session_state:
    st.session_state.baseline_value = 0.1
if 'variance_value' not in st.session_state:
    st.session_state.variance_value = 0.09

# 侧边栏 - 参数设置
with st.sidebar:
    st.header("📋 参数设置")
    
    # 数据文件上传
    st.subheader("数据文件上传（可选）")
    uploaded_file = st.file_uploader(
        "上传CSV文件",
        type=['csv'],
        help="上传CSV文件可自动计算基准值和方差。CSV文件应包含指标列，支持比例或均值类型指标。"
    )
    
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            if df.empty:
                st.error("CSV文件为空")
            else:
                st.session_state.uploaded_data = df
                st.success(f"✅ 成功读取文件，共 {len(df)} 行数据")
                st.info(f"文件列名: {', '.join(df.columns.tolist())}")
                
                # 自动计算基准值和方差
                first_column = df.columns[0]
                values = pd.to_numeric(df[first_column], errors='coerce').dropna()
                if len(values) > 0:
                    if metric_type == "proportion":
                        st.session_state.baseline_value = float(values.mean())
                        st.session_state.variance_value = float(st.session_state.baseline_value * (1 - st.session_state.baseline_value))
                    else:
                        st.session_state.baseline_value = float(values.mean())
                        st.session_state.variance_value = float(values.var(ddof=1))
        except Exception as e:
            st.error(f"❌ 文件读取失败: {str(e)}")
    
    st.divider()
    
    # 指标类型
    metric_type = st.selectbox(
        "指标类型",
        options=["proportion", "mean"],
        format_func=lambda x: "比例" if x == "proportion" else "均值",
        help="比例：适用于二分类指标（如转化率、点击率等）；均值：适用于连续型指标（如收入、时长等）。"
    )
    
    # 基准值
    baseline = st.number_input(
        "基准值",
        min_value=0.0,
        step=0.001,
        value=st.session_state.baseline_value,
        format="%.6f",
        key="baseline_input",
        help="对照组的预期指标值。比例类型请输入0-1之间的小数（如0.1表示10%），均值类型请输入具体数值。"
    )
    
    # 更新session state中的值
    st.session_state.baseline_value = baseline
    
    # 方差
    variance = st.number_input(
        "方差",
        min_value=0.0,
        step=0.001,
        value=st.session_state.variance_value,
        format="%.6f",
        key="variance_input",
        help="指标的方差值。对于比例类型，如果未上传文件，系统会根据基准值自动计算。"
    )
    
    # 更新session state中的值
    st.session_state.variance_value = variance
    
    # 如果是指标类型为比例，自动计算方差
    if metric_type == "proportion" and baseline > 0 and baseline < 1:
        auto_variance = baseline * (1 - baseline)
        if abs(variance - auto_variance) > 0.0001:  # 如果用户没有手动修改
            variance = auto_variance
            st.info(f"💡 比例类型自动计算方差: {variance:.6f}")
    
    st.divider()
    
    # MDE设置
    st.subheader("MDE设置")
    mde_start = st.number_input(
        "MDE开始值",
        min_value=0.0,
        step=0.001,
        value=0.01,
        format="%.3f",
        help="最小可检测效应（Minimum Detectable Effect）的起始值，作为基准值的比例（如0.01表示1%的提升）。"
    )
    mde_end = st.number_input(
        "MDE结束值",
        min_value=0.0,
        step=0.001,
        value=0.1,
        format="%.3f",
        help="最小可检测效应的结束值，作为基准值的比例。"
    )
    mde_step = st.number_input(
        "MDE步长",
        min_value=0.001,
        step=0.001,
        value=0.01,
        format="%.3f",
        help="MDE值的递增步长，用于生成MDE范围序列。"
    )
    
    st.divider()
    
    # 实验设置
    st.subheader("实验设置")
    k_value = st.number_input(
        "K值",
        min_value=0.1,
        step=0.1,
        value=1.0,
        format="%.1f",
        help="实验组与对照组的流量比例。例如，K=1表示实验组和对照组流量相等；K=2表示实验组流量是对照组的2倍。"
    )
    
    group_count = st.number_input(
        "实验组数量（不包括对照组）",
        min_value=1,
        step=1,
        value=1,
        help="不包括对照组的实验组数量。例如填写1表示1个对照组+1个实验组，共2个组别。"
    )
    
    total_groups = group_count + 1
    st.info(f"📊 将创建 1 个对照组 + {group_count} 个实验组 = {total_groups} 个组别")
    
    daily_traffic = st.number_input(
        "日活流量",
        min_value=1,
        step=1000,
        value=10000,
        help="预期的每日活跃用户数或访问量。"
    )
    
    traffic_ratio = st.number_input(
        "实验流量比例",
        min_value=0.01,
        max_value=1.0,
        step=0.01,
        value=0.5,
        format="%.2f",
        help="参与实验的流量占总流量的比例（0-1之间）。例如0.5表示50%的流量参与实验。"
    )
    
    st.divider()
    
    # 统计参数
    st.subheader("统计参数")
    significance_level = st.number_input(
        "显著性水平",
        min_value=0.001,
        max_value=0.1,
        step=0.001,
        value=0.05,
        format="%.3f",
        help="第一类错误率（α），通常设置为0.05（5%）。"
    )
    
    power = st.number_input(
        "统计功效",
        min_value=0.5,
        max_value=0.99,
        step=0.01,
        value=0.8,
        format="%.2f",
        help="统计功效（1-β），通常设置为0.8（80%），表示有80%的概率检测到真实存在的效应。"
    )
    
    # 计算按钮
    calculate_btn = st.button("🚀 计算样本量", type="primary", use_container_width=True)

# 主内容区
# 显示文件上传信息
if st.session_state.uploaded_data is not None:
    df = st.session_state.uploaded_data
    if not df.empty:
        first_column = df.columns[0]
        values = pd.to_numeric(df[first_column], errors='coerce').dropna()
        
        if len(values) > 0:
            if metric_type == "proportion":
                calculated_baseline = values.mean()
                calculated_variance = calculated_baseline * (1 - calculated_baseline)
            else:
                calculated_baseline = values.mean()
                calculated_variance = values.var(ddof=1)
            
            st.info(f"💡 从文件 '{first_column}' 列计算得出：基准值={calculated_baseline:.6f}, 方差={calculated_variance:.6f}（已自动填充到侧边栏）")

# 执行计算
if calculate_btn:
    # 输入验证
    if baseline <= 0:
        st.error("❌ 请输入有效的基准值")
    elif metric_type == "proportion" and (baseline < 0 or baseline > 1):
        st.error("❌ 比例类型的基准值必须在0-1之间")
    elif variance < 0:
        st.error("❌ 请输入有效的方差值")
    elif mde_start >= mde_end or mde_step <= 0:
        st.error("❌ 请输入有效的MDE范围（开始值、结束值和步长）")
    elif k_value <= 0:
        st.error("❌ 请输入有效的K值")
    elif group_count < 1:
        st.error("❌ 请输入有效的实验组数量")
    elif daily_traffic <= 0:
        st.error("❌ 请输入有效的日活流量")
    elif traffic_ratio <= 0 or traffic_ratio > 1:
        st.error("❌ 实验流量比例必须在0-1之间")
    elif significance_level <= 0 or significance_level >= 1:
        st.error("❌ 显著性水平必须在0-1之间")
    elif power <= 0 or power >= 1:
        st.error("❌ 统计功效必须在0-1之间")
    else:
        # 生成MDE序列
        mde_values = []
        current_mde = mde_start
        while current_mde <= mde_end:
            mde_values.append(round(current_mde, 6))
            current_mde += mde_step
        
        if len(mde_values) == 0:
            st.error("❌ MDE范围设置错误，无法生成有效的MDE序列")
        else:
            # 初始化计算器
            calculator = SampleSizeCalculator(
                significance_level=significance_level,
                power=power
            )
            
            # 计算结果
            results = []
            with st.spinner("正在计算样本量..."):
                for mde in mde_values:
                    try:
                        if metric_type == "proportion":
                            control_sample_size = calculator.calculate_proportion_sample_size(
                                baseline=baseline,
                                mde=mde,
                                k=k_value
                            )
                        else:
                            control_sample_size = calculator.calculate_mean_sample_size(
                                baseline=baseline,
                                variance=variance,
                                mde=mde,
                                k=k_value
                            )
                        
                        if math.isinf(control_sample_size) or control_sample_size <= 0:
                            continue
                        
                        treatment_sample_size = math.ceil(control_sample_size * k_value)
                        total_sample_size = control_sample_size + treatment_sample_size * group_count
                        experiment_days = math.ceil(total_sample_size / (daily_traffic * traffic_ratio))
                        
                        results.append({
                            'MDE': f"{mde * 100:.2f}%",
                            'MDE值': mde,
                            '对照组': control_sample_size,
                            '每组实验组': treatment_sample_size,
                            '总样本': total_sample_size,
                            '实验天数': experiment_days
                        })
                    except Exception as e:
                        st.warning(f"MDE {mde:.2%} 计算失败: {str(e)}")
                        continue
            
            if len(results) == 0:
                st.error("❌ 计算失败：无法生成有效结果。请检查输入参数是否正确。")
            else:
                st.session_state.results = pd.DataFrame(results)

# 显示结果
if st.session_state.results is not None and not st.session_state.results.empty:
    st.header("📊 计算结果")
    
    # 结果表格
    st.subheader("样本量计算结果表")
    
    # 准备显示用的DataFrame（不包含MDE值列）
    display_df = st.session_state.results[['MDE', '对照组', '每组实验组', '总样本', '实验天数']].copy()
    
    st.dataframe(
        display_df.style.format({
            '对照组': '{:,}',
            '每组实验组': '{:,}',
            '总样本': '{:,}',
            '实验天数': '{:,}'
        }),
        use_container_width=True,
        height=400
    )
    
    # 导出CSV按钮
    csv_data = st.session_state.results.to_csv(index=False, encoding='utf-8-sig')
    st.download_button(
        label="📥 导出CSV",
        data=csv_data,
        file_name=f"样本量计算结果_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )
    
    # 样本量趋势图
    st.subheader("样本量趋势图")
    
    fig = go.Figure()
    
    # 准备数据
    mde_numeric = st.session_state.results['MDE值'].values
    control_data = st.session_state.results['对照组'].values
    treatment_data = st.session_state.results['每组实验组'].values
    total_data = st.session_state.results['总样本'].values
    
    # 添加三条线
    fig.add_trace(go.Scatter(
        x=mde_numeric * 100,  # 转换为百分比
        y=control_data,
        mode='lines+markers',
        name='对照组样本量',
        line=dict(color='rgb(37, 99, 235)', width=2),
        marker=dict(size=5)
    ))
    
    fig.add_trace(go.Scatter(
        x=mde_numeric * 100,
        y=treatment_data,
        mode='lines+markers',
        name='每组实验组样本量',
        line=dict(color='rgb(16, 185, 129)', width=2, dash='dash'),
        marker=dict(size=5)
    ))
    
    fig.add_trace(go.Scatter(
        x=mde_numeric * 100,
        y=total_data,
        mode='lines+markers',
        name='总样本量',
        line=dict(color='rgb(239, 68, 68)', width=2),
        marker=dict(size=5)
    ))
    
    # 更新布局
    fig.update_layout(
        xaxis_title='MDE (%)',
        yaxis_title='样本量',
        hovermode='x unified',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        height=500,
        template='plotly_white',
        yaxis=dict(
            tickformat=','
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)

