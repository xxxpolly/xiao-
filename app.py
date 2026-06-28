from flask import Flask, render_template, jsonify
import pandas as pd
import os

app = Flask(__name__)

# 读取数据
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data', 'csv')

stalls = pd.read_csv(os.path.join(DATA_DIR, 'stalls.csv'), encoding='utf-8-sig')
dishes = pd.read_csv(os.path.join(DATA_DIR, 'dishes.csv'), encoding='utf-8-sig')
orders = pd.read_csv(os.path.join(DATA_DIR, 'orders.csv'), encoding='utf-8-sig')
order_items = pd.read_csv(os.path.join(DATA_DIR, 'order_items.csv'), encoding='utf-8-sig')
waste = pd.read_csv(os.path.join(DATA_DIR, 'waste_records.csv'), encoding='utf-8-sig')

# ===== 数据处理 =====

# Q1: 三个餐段的订单数
meal_period_orders = orders.groupby('meal_period').size().reset_index(name='count')

# Q2: 5种浪费原因的次数
waste_reasons = waste['reason'].value_counts().reset_index()
waste_reasons.columns = ['reason', 'count']

# Q3: 总营业额
order_items['金额'] = order_items['quantity'] * order_items['unit_price']
total_revenue = order_items['金额'].sum()

# Q4: 销量前5的菜名
sales_by_dish = order_items.groupby('dish_id')['quantity'].sum().reset_index()
sales_by_dish = sales_by_dish.merge(dishes[['id', 'name']], left_on='dish_id', right_on='id')
top_5_sales = sales_by_dish.nlargest(5, 'quantity')[['name', 'quantity']]

# Q5: 各档口营业额排名
order_items_with_stall = order_items.merge(dishes[['id', 'stall_id']], left_on='dish_id', right_on='id')
revenue_by_stall = order_items_with_stall.groupby('stall_id')['金额'].sum().reset_index()
revenue_by_stall = revenue_by_stall.merge(stalls[['id', 'name']], left_on='stall_id', right_on='id')
revenue_by_stall = revenue_by_stall.sort_values('金额', ascending=False)

# ===== 路由 =====

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/q1')
def api_q1():
    """Q1: 三个餐段的订单数"""
    data = meal_period_orders.to_dict('records')
    return jsonify({
        'data': data,
        'total': len(orders),
        'max_period': meal_period_orders.loc[meal_period_orders['count'].idxmax(), 'meal_period']
    })

@app.route('/api/q2')
def api_q2():
    """Q2: 5种浪费原因的次数"""
    data = waste_reasons.to_dict('records')
    return jsonify(data)

@app.route('/api/q3')
def api_q3():
    """Q3: 总营业额"""
    return jsonify({
        'total_revenue': round(total_revenue, 2),
        'currency': 'CNY'
    })

@app.route('/api/q4')
def api_q4():
    """Q4: 销量前5的菜品"""
    data = top_5_sales.to_dict('records')
    return jsonify(data)

@app.route('/api/q5')
def api_q5():
    """Q5: 各档口营业额排名"""
    data = revenue_by_stall[['name', '金额']].to_dict('records')
    return jsonify(data)

@app.route('/api/q6')
def api_q6():
    """Q6: 自定义分析 - 高销量且高浪费的菜品"""
    # 计算每道菜的销量和浪费量
    sales_per_dish = order_items.groupby('dish_id')['quantity'].sum().reset_index()
    sales_per_dish.columns = ['dish_id', 'sales_qty']
    
    waste_per_dish = waste.groupby('dish_id')['waste_weight_g'].sum().reset_index()
    waste_per_dish.columns = ['dish_id', 'waste_weight']
    
    # 合并数据
    dish_analysis = sales_per_dish.merge(waste_per_dish, on='dish_id', how='left')
    dish_analysis['waste_weight'] = dish_analysis['waste_weight'].fillna(0)
    
    # 计算浪费率 (浪费重量/销量/单位重量)
    dish_analysis = dish_analysis.merge(dishes[['id', 'name', 'portion_weight_g']], 
                                        left_on='dish_id', right_on='id')
    
    # 计算浪费率百分比
    dish_analysis['waste_rate'] = (dish_analysis['waste_weight'] / 
                                    (dish_analysis['sales_qty'] * dish_analysis['portion_weight_g']) * 100).round(2)
    
    # 只看销量> 50且浪费> 0的菜
    high_waste_sales = dish_analysis[
        (dish_analysis['sales_qty'] > 50) & 
        (dish_analysis['waste_weight'] > 0)
    ].nlargest(10, 'waste_weight')[['name', 'sales_qty', 'waste_weight', 'waste_rate']]
    
    return jsonify(high_waste_sales.to_dict('records'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
