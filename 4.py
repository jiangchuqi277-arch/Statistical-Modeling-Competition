import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')  # 忽略无关警告

# ===================== 1. 读取数据（适配你的表格路径） =====================
# 替换为你的主营业务收入表实际路径，记得加r
file_path = r"D:\2\工业企业主营业务收入.xlsx"
df_revenue = pd.read_excel(file_path)
print(f"✅ 数据读取成功：{df_revenue.shape[0]}行 × {df_revenue.shape[1]}列")
print("📌 原始数据前5行预览：")
print(df_revenue.head())

# ===================== 2. 数据预处理（核心修正：适配你的表格结构） =====================
# 2.1 提取年份（第一列"地区"是年份，如2021年→2021）
df_revenue['年份'] = df_revenue['地区'].str.replace('年', '').astype(int)
df_revenue = df_revenue.drop(columns=['地区'])  # 删除原始地区列

# 2.2 提取省份列（除了年份列，其余都是中文省份）
province_cols = [col for col in df_revenue.columns if col != '年份']
years = sorted(df_revenue['年份'].tolist())
print(f"\n✅ 数据结构识别：")
print(f"   年份范围：{min(years)} - {max(years)}（共{len(years)}年）")
print(f"   省份数量：{len(province_cols)}个（覆盖所有省份）")

# 2.3 转长格式（方便按省份时间序列插值）
df_long = pd.melt(
    df_revenue,
    id_vars=['年份'],
    value_vars=province_cols,
    var_name='省份中文',
    value_name='制造业主营业务收入_亿元'
)
# 转为数值类型，处理异常值
df_long['制造业主营业务收入_亿元'] = pd.to_numeric(df_long['制造业主营业务收入_亿元'], errors='coerce')
print(f"\n✅ 转为长格式完成：{df_long.shape[0]}行数据")

# ===================== 3. 线性插值补全缺失值（核心步骤） =====================
df_interpolated = df_long.copy()
# 按每个省份单独插值，保证时间序列连续性
for province in df_interpolated['省份中文'].unique():
    province_data = df_interpolated[df_interpolated['省份中文'] == province].sort_values('年份')
    # 双向线性插值，补全2019-2021年缺失值
    province_data['制造业主营业务收入_亿元'] = province_data['制造业主营业务收入_亿元'].interpolate(
        method='linear', limit_direction='both'
    )
    df_interpolated.loc[df_interpolated['省份中文'] == province] = province_data

# 验证插值结果：无缺失值
final_missing = df_interpolated['制造业主营业务收入_亿元'].isnull().sum()
print(f"\n✅ 插值完成！缺失值数量：{final_missing}（0=完全补全）")
# 保留2位小数，符合财务数据规范
df_interpolated['制造业主营业务收入_亿元'] = df_interpolated['制造业主营业务收入_亿元'].round(2)

# ===================== 4. 生成长/宽两种格式（适配后续使用） =====================
# 4.1 长格式（重点：用于和你的总表按「省份+年份」合并）
df_long_final = df_interpolated.sort_values(['省份中文', '年份']).reset_index(drop=True)
# 4.2 宽格式（和原始表结构一致，便于查看/核对）
df_wide_final = df_interpolated.pivot_table(
    index='年份',
    columns='省份中文',
    values='制造业主营业务收入_亿元'
).reset_index()[['年份'] + province_cols]

# ===================== 5. 保存结果（保存到你的D:\2\文件夹） =====================
long_save_path = r"D:\2\制造业主营业务收入_插值后_长格式.xlsx"
wide_save_path = r"D:\2\制造业主营业务收入_插值后_宽格式.xlsx"
df_long_final.to_excel(long_save_path, index=False, engine='openpyxl')
df_wide_final.to_excel(wide_save_path, index=False, engine='openpyxl')

# ===================== 6. 运行结果提示 =====================
print("\n" + "="*70)
print("🎉 线性插值补全成功！所有2019-2021年缺失值已补全")
print(f"📁 长格式文件保存至：{long_save_path}（用于和总表合并）")
print(f"📁 宽格式文件保存至：{wide_save_path}（用于核对数据）")
print(f"📊 数据精度：保留2位小数，可直接用于计算工业增加值率")
print("="*70)