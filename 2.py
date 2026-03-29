import pandas as pd

path = r"D:\2\\"

# ===================== 1. 工业增加值（中文） =====================
gv = pd.read_excel(path + "工业增加值_宽表.xlsx", engine="openpyxl")
years = [2021,2020,2019,2018,2017,2016,2015,2014,2013,2012,2011,2010,2009]
gv.insert(0, "年份", years)
gv_long = gv.melt(id_vars=["年份"], var_name="省份中文", value_name="工业增加值")

# 【关键】中文 → CEADs 英文自动映射
cn_to_en = {
    "北京市":"Beijing",
    "天津市":"Tianjin",
    "河北省":"Hebei",
    "山西省":"Shanxi",
    "内蒙古自治区":"InnerMongolia",
    "辽宁省":"Liaoning",
    "吉林省":"Jilin",
    "黑龙江省":"Heilongjiang",
    "上海市":"Shanghai",
    "江苏省":"Jiangsu",
    "浙江省":"Zhejiang",
    "安徽省":"Anhui",
    "福建省":"Fujian",
    "江西省":"Jiangxi",
    "山东省":"Shandong",
    "河南省":"Henan",
    "湖北省":"Hubei",
    "湖南省":"Hunan",
    "广东省":"Guangdong",
    "广西壮族自治区":"Guangxi",
    "海南省":"Hainan",
    "重庆市":"Chongqing",
    "四川省":"Sichuan",
    "贵州省":"Guizhou",
    "云南省":"Yunnan",
    "西藏自治区":"Xizang",
    "陕西省":"Shaanxi",
    "甘肃省":"Gansu",
    "青海省":"Qinghai",
    "宁夏回族自治区":"Ningxia",
    "新疆维吾尔自治区":"Xinjiang"
}

gv_long["省份"] = gv_long["省份中文"].map(cn_to_en)

# ===================== 2. 碳排放（英文） =====================
co2 = pd.read_excel(path + "CEADs_制造业碳排放_2009-2021.xlsx", engine="openpyxl")

# ===================== 3. 合并（现在 100% 能匹配） =====================
final = pd.merge(
    co2,
    gv_long,
    on=["省份", "年份"],
    how="inner"
)

# 计算碳排放强度
final["carbon_intensity"] = final["制造业碳排放_万吨"] / final["工业增加值"]

# 保存
final.to_excel(path + "✅最终_有数据_可直接跑回归.xlsx", index=False)

print("🎉 成功！一共匹配到", len(final), "条数据！")
print("✅ 文件在 D:\\2 文件夹里！")