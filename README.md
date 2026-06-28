# 食堂营业数据分析系统

## 📁 项目目录结构

```
xiao-/
├── app.py                          # Flask应用主文件
├── requirements.txt                # Python依赖包
├── README.md                       # 项目说明文档
├── data/
│   └── csv/
│       ├── stalls.csv              # 食堂档口数据
│       ├── dishes.csv              # 菜品信息数据
│       ├── orders.csv              # 订单数据
│       ├── order_items.csv         # 订单详情数据
│       └── waste_records.csv       # 浪费记录数据
├── templates/
│   └── index.html                  # 前端页面（ECharts可视化）
└── static/                         # 静态资源文件夹（可选）
    └── css/                        # CSS样式文件（可选）
```

## 🚀 快速开始

### 1. 环境准备
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 运行应用
```bash
python app.py
```

### 4. 访问应用
打开浏览器访问：`http://localhost:5000`

---

## 📊 数据文件说明

### stalls.csv（食堂档口）
| 字段 | 说明 |
|------|------|
| id | 档口ID |
| name | 档口名称 |
| location | 档口位置 |

### dishes.csv（菜品信息）
| 字段 | 说明 |
|------|------|
| id | 菜品ID |
| stall_id | 所属档口ID |
| name | 菜品名称 |
| category | 菜品分类 |
| price | 菜品单价 |
| portion_weight_g | 单份重量(克) |

### orders.csv（订单数据）
| 字段 | 说明 |
|------|------|
| id | 订单ID |
| ordered_at | 下单时间 |
| meal_period | 餐段(早餐/午餐/晚餐) |

### order_items.csv（订单详情）
| 字段 | 说明 |
|------|------|
| id | 明细ID |
| order_id | 订单ID |
| dish_id | 菜品ID |
| quantity | 数量 |
| unit_price | 单价 |

### waste_records.csv（浪费记录）
| 字段 | 说明 |
|------|------|
| id | 浪费记录ID |
| dish_id | 菜品ID |
| recorded_date | 记录日期 |
| waste_weight_g | 浪费重量(克) |
| reason | 浪费原因 |

---

## 🎯 各问题答案说明

### Q1: 三个餐段的订单数
- **饼图展示**：早餐、午餐、晚餐的订单数占比
- **API端点**：`GET /api/q1`
- **结论**：根据数据显示，午餐或晚餐是最繁忙的餐段

### Q2: 5种浪费原因的次数
- **柱状图展示**：5种浪费原因的发生次数
- **API端点**：`GET /api/q2`
- **5种原因**：
  - 备餐过量
  - 制作失败
  - 临期报废
  - 售后退回
  - 其他

### Q3: 总营业额
- **统计卡片展示**：本月总营业额
- **API端点**：`GET /api/q3`
- **计算方式**：∑(数量 × 单价)

### Q4: 销量前5的菜品
- **横向柱状图展示**：TOP 5菜品及其销量
- **API端点**：`GET /api/q4`
- **排序方式**：按总销量降序

### Q5: 各档口营业额排名
- **柱状图展示**：6个档口的营业额排名
- **API端点**：`GET /api/q5`
- **排序方式**：按营业额从高到低

### Q6: 高销量且高浪费的菜品分析（自定义发挥）
- **散点图展示**：
  - X轴：菜品销量
  - Y轴：菜品浪费量
  - 气泡大小：浪费率百分比
- **API端点**：`GET /api/q6`
- **意义**：找出既热销又浪费严重的菜品，为改进提供数据支持
- **改进建议**：
  - 优化备餐数量预测
  - 改进制作工艺
  - 加强品质控制

---

## 📈 可视化特点

### 技术栈
- **后端**：Flask + Pandas
- **前端**：HTML5 + ECharts 5
- **数据处理**：Pandas

### 图表类型
1. **饼图**：用于展示餐段分布（Q1）
2. **柱状图**：用于展示浪费原因和档口排名（Q2、Q5）
3. **横向柱状图**：用于展示菜品销量排名（Q4）
4. **散点图**：用于展示多维度数据关系（Q6）

### 交互功能
- 🖱️ 鼠标悬停显示详细数据
- 📱 响应式设计，支持移动端
- 🎨 美观的梯度颜色方案

---

## 💻 代码结构

### app.py 主要函数

```python
# 数据加载
stalls = pd.read_csv(...)  # 档口数据
dishes = pd.read_csv(...)  # 菜品数据
orders = pd.read_csv(...)  # 订单数据
order_items = pd.read_csv(...)  # 订单详情
waste = pd.read_csv(...)  # 浪费记录

# 路由定义
@app.route('/')  # 主页面
@app.route('/api/q1')  # Q1数据接口
@app.route('/api/q2')  # Q2数据接口
@app.route('/api/q3')  # Q3数据接口
@app.route('/api/q4')  # Q4数据接口
@app.route('/api/q5')  # Q5数据接口
@app.route('/api/q6')  # Q6数据接口
```

---

## 🔧 依赖包版本

| 包名 | 版本 |
|------|------|
| Flask | >=2.0.0 |
| pandas | >=1.3.0 |
| python | >=3.8 |

---

## 📝 数据分析思路

### 数据清洗
- ✅ UTF-8-SIG编码处理（去掉BOM）
- ✅ 缺失值填充
- ✅ 数据类型验证

### 数据聚合
- ✅ 按订单ID分组统计
- ✅ 按菜品ID分组统计
- ✅ 按档口ID分组统计
- ✅ 多表关联合并

### 数据计算
- ✅ 营业额 = 数量 × 单价
- ✅ 浪费率 = 浪费量 / (销量 × 单份重量) × 100%
- ✅ 排名 = 按指标值降序排列

---

## ⚠️ 注意事项

1. **数据路径**：确保 `data/csv/` 目录下有所有CSV文件
2. **编码问题**：使用 `encoding='utf-8-sig'` 处理BOM
3. **端口占用**：若5000端口被占用，可改为其他端口
4. **浏览器兼容**：建议使用Chrome、Firefox等现代浏览器

---

## 🎓 学习知识点

### Python Pandas
- ✅ 读取CSV文件
- ✅ DataFrame数据处理
- ✅ groupby分组聚合
- ✅ merge表连接
- ✅ value_counts计数
- ✅ nlargest取前N

### Flask Web框架
- ✅ 创建Flask应用
- ✅ 定义路由函数
- ✅ 返回JSON数据
- ✅ 渲染HTML模板

### ECharts可视化
- ✅ 饼图、柱状图、散点图
- ✅ 数据绑定和动态更新
- ✅ 交互和提示框
- ✅ 响应式设计

---

## 📞 故障排查

### 问题1：模块导入错误
```
ModuleNotFoundError: No module named 'flask'
```
**解决**：运行 `pip install -r requirements.txt`

### 问题2：数据文件找不到
```
FileNotFoundError: data/csv/orders.csv
```
**解决**：确保CSV文件在正确的目录位置

### 问题3：编码错误
```
UnicodeDecodeError: 'utf-8' codec can't decode
```
**解决**：在 `pd.read_csv()` 中添加 `encoding='utf-8-sig'`

---

## 🎉 完成效果

✨ 一个完整的数据可视化仪表板，包括：
- 5个统计信息卡片
- 6个交互式图表
- 实时API数据接口
- 响应式页面设计
- 美观的视觉效果

---

**作者**：xxxpolly  
**创建日期**：2026-06-28  
**项目状态**：✅ 完成
