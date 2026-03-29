import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# ===================== 1. 读取所有文件（固定路径，无需修改） =====================
print("=== 1. 读取所有数据文件 ===")
# 核心总表（含省份、年份、碳排放、工业增加值、就业人数）
df_total = pd.read_excel(r"D:\2\数据总.xlsx")
print(f"✅ 核心总表：{df_total.shape[0]}行 × {df_total.shape[1]}列")

# 主营业务收入表（年份列名："年份"）
df_revenue_wide = pd.read_excel(r"D:\2\制造业主营业务收入_插值后_宽格式.xlsx")
# 资产总计表（年份列名："地区"）
df_asset_wide = pd.read_excel(r"D:\2\工业企业资产总计.xlsx")
# 利润表（年份列名："地区"）
df_profit_wide = pd.read_excel(r"D:\2\工业企业利润.xlsx")
print(f"✅ 所有文件读取成功：收入表、资产表、利润表")

# ===================== 2. 逐个处理表格（适配不同列名，宽转长） =====================
print("\n=== 2. 处理表格格式（宽转长） ===")
# 2.1 处理主营业务收入表（年份列名："年份"）
def process_revenue(df):
    year_col = '年份'
    df_long = pd.melt(
        df,
        id_vars=[year_col],
        value_vars=[col for col in df.columns if col != year_col],
        var_name='省份中文',
        value_name='制造业主营业务收入_亿元'
    )
    df_long['年份'] = df_long[year_col].astype(int)
    return df_long[['省份中文', '年份', '制造业主营业务收入_亿元']]

df_revenue = process_revenue(df_revenue_wide)
print(f"✅ 主营业务收入表：{df_revenue.shape}行（处理完成）")

# 2.2 处理资产总计表（年份列名："地区"，格式如"2021年"）
def process_asset_profit(df, value_col):
    year_col = '地区'
    df_long = pd.melt(
        df,
        id_vars=[year_col],
        value_vars=[col for col in df.columns if col != year_col],
        var_name='省份中文',
        value_name=value_col
    )
    # 处理年份："2021年"→2021（整数）
    df_long['年份'] = df_long[year_col].str.replace('年', '').astype(int)
    return df_long[['省份中文', '年份', value_col]]

df_asset = process_asset_profit(df_asset_wide, '制造业资产总计_亿元')
df_profit = process_asset_profit(df_profit_wide, '制造业利润总额_亿元')
print(f"✅ 资产表+利润表：各{df_asset.shape}行（处理完成）")

# ===================== 3. 合并所有数据（确保无缺失） =====================
print("\n=== 3. 合并所有数据 ===")
# 3.1 总表 + 主营业务收入
df_step1 = pd.merge(
    df_total,
    df_revenue,
    on=['省份中文', '年份'],
    how='left',
    validate='1:1'
)
# 3.2 + 资产总计
df_step2 = pd.merge(
    df_step1,
    df_asset,
    on=['省份中文', '年份'],
    how='left',
    validate='1:1'
)
# 3.3 + 利润总额
df_final = pd.merge(
    df_step2,
    df_profit,
    on=['省份中文', '年份'],
    how='left',
    validate='1:1'
)

# 检查合并结果
key_cols = ['制造业主营业务收入_亿元', '制造业资产总计_亿元', '制造业利润总额_亿元']
print(f"✅ 合并后总规模：{df_final.shape[0]}行 × {df_final.shape[1]}列")
for col in key_cols:
    missing = df_final[col].isnull().sum()
    print(f"   {col}：缺失{missing}个（0个=正常）")

# ===================== 4. 计算3个增效指标（核心步骤） =====================
print("\n=== 4. 计算3个增效指标 ===")
# 4.1 制造业全员劳动生产率（万元/人）= 工业增加值 ÷ 就业人数
df_final['制造业全员劳动生产率_万元每人'] = (
    df_final['工业增加值（亿元）'] / df_final['制造业城镇单位就业人员_万人']
).round(2)
print(f"✅ 1. 全员劳动生产率：计算完成")

# 4.2 制造业工业增加值率（%）= 工业增加值 ÷ 主营业务收入 × 100%
df_final['制造业工业增加值率_百分比'] = (
    df_final['工业增加值（亿元）'] / df_final['制造业主营业务收入_亿元'] * 100
).round(2)
print(f"✅ 2. 工业增加值率：计算完成")

# 4.3 制造业总资产贡献率（%）= 利润总额 ÷ 资产总计 × 100%
df_final['制造业总资产贡献率_百分比'] = (
    df_final['制造业利润总额_亿元'] / df_final['制造业资产总计_亿元'] * 100
).round(2)
df_final['制造业总资产贡献率_百分比'] = df_final['制造业总资产贡献率_百分比'].replace([np.inf, -np.inf], 0)
print(f"✅ 3. 总资产贡献率：计算完成")

# ===================== 5. 整理熵权法5个核心指标 =====================
print("\n=== 5. 整理熵权法专用表 ===")
# 重命名碳排放强度列（统一格式）
df_final = df_final.rename(columns={'carbon_intensity': '制造业碳排放强度_吨每亿元'})

# 熵权法5指标（2减碳+3增效）
entropy_cols = [
    '制造业碳排放强度_吨每亿元',    # 减碳1
    '制造业人均碳排放_吨每人',      # 减碳2
    '制造业全员劳动生产率_万元每人',# 增效1
    '制造业工业增加值率_百分比',    # 增效2
    '制造业总资产贡献率_百分比'     # 增效3
]

# 提取熵权法专用表
df_entropy = df_final[['省份中文', '年份'] + entropy_cols].copy()

# ===================== 6. 保存最终文件（保存到D:\2\文件夹） =====================
print("\n=== 6. 保存结果文件 ===")
# 6.1 完整表（含所有原始数据+计算指标）
full_path = r"D:\2\【最终完整表】所有数据+3个增效指标+5个熵权法指标.xlsx"
df_final.to_excel(full_path, index=False, engine='openpyxl')

# 6.2 熵权法专用表（直接用于后续计算）
entropy_path = r"D:\2\【熵权法专用表】5个核心指标.xlsx"
df_entropy.to_excel(entropy_path, index=False, engine='openpyxl')

print(f"🎉 所有操作完成！")
print(f"📁 完整表保存至：{full_path}")
print(f"📁 熵权法专用表保存至：{entropy_path}")
print(f"\n📊 熵权法5指标预览（前5行）：")
print(df_entropy.head())