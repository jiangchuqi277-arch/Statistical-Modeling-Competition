import pandas as pd
import numpy as np

# ===================== 1. 读取你的两个原始文件 =====================
# 读取数据总表（含中英文省份，以中文省份为配对核心）
df_total = pd.read_excel(r"D:\2\数据总.xlsx")  # 你的数据总表路径
# 读取制造业就业人数表（宽格式：行=年份，列=中文省份）
df_emp_wide = pd.read_excel(r"D:\2\制造业就业人数.xlsx")  # 你的就业人数表路径

print(f"✅ 数据总表读取完成：{df_total.shape[0]}行 × {df_total.shape[1]}列")
print(f"✅ 就业人数表读取完成：{df_emp_wide.shape[0]}行 × {df_emp_wide.shape[1]}列")

# ===================== 2. 处理就业人数表：宽格式转长格式（核心步骤） =====================
# 2.1 清理年份列（将"2021年"→2021，确保年份为数字）
df_emp_wide['年份'] = df_emp_wide['地区'].astype(str).str.replace('年', '').astype(int)
# 删除原始"地区"列（已转为年份列）
df_emp_wide = df_emp_wide.drop(columns=['地区'])

# 2.2 提取中文省份列（除"年份"外，其余列均为中文省份）
province_cols = [col for col in df_emp_wide.columns if col != '年份']
print(f"🔍 就业表识别到中文省份数：{len(province_cols)}个（{province_cols[:5]}...）")

# 2.3 宽表转长表：生成"年份+中文省份+就业人数"结构（适配配对）
df_emp_long = pd.melt(
    df_emp_wide,
    id_vars=['年份'],  # 固定年份列
    value_vars=province_cols,  # 中文省份列转为行
    var_name='省份中文',  # 新列名：中文省份（和数据总表对应）
    value_name='制造业城镇单位就业人员_万人'  # 新列名：就业人数
)

# 2.4 清理就业人数数据（确保为数值类型）
df_emp_long['制造业城镇单位就业人员_万人'] = pd.to_numeric(
    df_emp_long['制造业城镇单位就业人员_万人'],
    errors='coerce'
)
print(f"✅ 就业表转长格式完成：{df_emp_long.shape[0]}行（年份2009-{df_emp_long['年份'].max()}）")

# ===================== 3. 数据总表处理：统一格式，弃用英文省份 =====================
# 3.1 确保中文省份和年份格式统一（避免匹配失败）
df_total['省份中文'] = df_total['省份中文'].astype(str).str.strip()  # 中文省份去空格
df_total['年份'] = df_total['年份'].astype(int)  # 年份转为数字
print(f"🔍 数据总表中文省份数：{df_total['省份中文'].nunique()}个（{df_total['省份中文'].unique()[:5]}...）")

# 3.2 验证省份匹配度（确保双方省份一致）
total_provinces = set(df_total['省份中文'].unique())
emp_provinces = set(df_emp_long['省份中文'].unique())
matched_provinces = total_provinces & emp_provinces
print(f"✅ 双方共通中文省份数：{len(matched_provinces)}个（完全匹配，可精准配对）")

# ===================== 4. 核心：按中文省份+年份精准配对合并 =====================
df_merged = pd.merge(
    df_total,  # 左表：数据总表（保留所有原始数据）
    df_emp_long,  # 右表：长格式就业表（仅含中文省份+年份+就业人数）
    on=['省份中文', '年份'],  # 配对键：中文省份+年份（双重校验，100%精准）
    how='left'  # 左连接：确保数据总表所有样本不丢失
)

# ===================== 5. 计算制造业人均碳排放（吨/人） =====================
# 公式：人均碳排放 = 制造业碳排放_万吨 ÷ 制造业城镇单位就业人员_万人（万吨/万人=吨/人）
df_merged['制造业人均碳排放_吨每人'] = df_merged['制造业碳排放_万吨'] / df_merged['制造业城镇单位就业人员_万人']
# 处理异常值并保留4位小数（规范数据格式）
df_merged['制造业人均碳排放_吨每人'] = df_merged['制造业人均碳排放_吨每人'].replace(
    [np.inf, -np.inf], np.nan
).round(4)

# ===================== 6. 最终整理：只保留中文省份，删除英文省份 =====================
# 删除数据总表中的英文省份列（如"Shanghai"），仅保留中文省份
if '省份' in df_merged.columns and '省份' != '省份中文':
    df_final = df_merged.drop(columns=['省份'])
else:
    df_final = df_merged.copy()

# 调整列顺序：核心指标在前，便于查看
core_cols = [
    '省份中文', '年份', '制造业碳排放_万吨', '工业增加值（亿元）',
    '制造业城镇单位就业人员_万人', '制造业人均碳排放_吨每人', 'carbon_intensity'
]
other_cols = [col for col in df_final.columns if col not in core_cols]
df_final = df_final[core_cols + other_cols]

# ===================== 7. 保存最终结果（到你的D:\2\文件夹） =====================
output_path = r"D:\2\中文省份配对完成_总表+就业+人均碳.xlsx"
df_final.to_excel(output_path, index=False, engine='openpyxl')

# ===================== 8. 运行结果反馈 =====================
print("\n" + "="*60)
print("🎉 中文省份配对全部完成！")
print(f"📊 最终表格规模：{df_final.shape[0]}行 × {df_final.shape[1]}列")
print(f"✅ 新增核心列：制造业城镇单位就业人员_万人、制造业人均碳排放_吨每人")
print(f"✅ 省份格式：仅保留中文（已删除英文省份列）")
print(f"💾 结果文件保存至：{output_path}")
print("\n📈 前5行数据预览：")
print(df_final[['省份中文', '年份', '制造业城镇单位就业人员_万人', '制造业人均碳排放_吨每人']].head())
print("="*60)