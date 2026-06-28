from flask import Flask, render_template, jsonify
import pandas as pd
import os
import traceback

app = Flask(__name__)

# 读取数据
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data', 'csv')

print(f"BASE_DIR: {BASE_DIR}")
print(f"DATA_DIR: {DATA_DIR}")
print(f"数据文件是否存在:")

try:
    stalls = pd.read_csv(os.path.join(DATA_DIR, 'stalls.csv'), encoding='utf-8-sig')
    print(f"✓ stalls.csv 加载成功 ({len(stalls)}条)")
except Exception as e:
    print(f"✗ stalls.csv 加载失败: {e}")

try:
    dishes = pd.read_csv(os.path.join(DATA_DIR, 'dishes.csv'), encoding='utf-8-sig')
    print(f"✓ dishes.csv 加载成功 ({len(dishes)}条)")
except Exception as e:
    print(f"✗ dishes.csv 加载失败: {e}")

try:
    orders = pd.read_csv(os.path.join(DATA_DIR, 'orders.csv'), encoding='utf-8-sig')
    print(f"✓ orders.csv 加载成功 ({len(orders)}条)")
except Exception as e:
    print(f"✗ orders.csv 加载失败: {e}")

try:
    order_items = pd.read_csv(os.path.join(DATA_DIR, 'order_items.csv'), encoding='utf-8-sig')
    print(f"✓ order_items.csv 加载成功 ({len(order_items)}条)")
except Exception as e:
    print(f"✗ order_items.csv 加载失败: {e}")

try:
    waste = pd.read_csv(os.path.join(DATA_DIR, 'waste_records.csv'), encoding='utf-8-sig')
    print(f"✓ waste_records.csv 加载成功 ({len(waste)}条)")
except Exception as e:
    print(f"✗ waste_records.csv 加载失败: {e}")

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

# Q6: 高销量且高浪费的菜品
sales_per_dish = order_items.groupby('dish_id')['quantity'].sum().reset_index()
sales_per_dish.columns = ['dish_id', 'sales_qty']
waste_per_dish = waste.groupby('dish_id')['waste_weight_g'].sum().reset_index()
waste_per_dish.columns = ['dish_id', 'waste_weight']
dish_analysis = sales_per_dish.merge(waste_per_dish, on='dish_id', how='left')
dish_analysis['waste_weight'] = dish_analysis['waste_weight'].fillna(0)
dish_analysis = dish_analysis.merge(dishes[['id', 'name', 'portion_weight_g']], left_on='dish_id', right_on='id')
dish_analysis['waste_rate'] = (dish_analysis['waste_weight'] / (dish_analysis['sales_qty'] * dish_analysis['portion_weight_g']) * 100).round(2)
high_waste_sales = dish_analysis[(dish_analysis['sales_qty'] > 50) & (dish_analysis['waste_weight'] > 0)].nlargest(10, 'waste_weight')[['name', 'sales_qty', 'waste_weight', 'waste_rate']]

# ===== 路由 =====

@app.route('/')
def index():
    """主页面 - 使用shixun.html模板"""
    return render_template('shixun.html')

@app.route('/api/q1')
def api_q1():
    """Q1: 三个餐段的订单数"""
    try:
        data = meal_period_orders.to_dict('records')
        return jsonify({
            'status': 'success',
            'data': data,
            'total': len(orders),
            'max_period': meal_period_orders.loc[meal_period_orders['count'].idxmax(), 'meal_period']
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e), 'traceback': traceback.format_exc()}), 500

@app.route('/api/q2')
def api_q2():
    """Q2: 5种浪费原因的次数"""
    try:
        data = waste_reasons.to_dict('records')
        return jsonify({'status': 'success', 'data': data})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/q3')
def api_q3():
    """Q3: 总营业额"""
    try:
        return jsonify({
            'status': 'success',
            'total_revenue': round(total_revenue, 2),
            'currency': 'CNY'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/q4')
def api_q4():
    """Q4: 销量前5的菜品"""
    try:
        data = top_5_sales.to_dict('records')
        return jsonify({'status': 'success', 'data': data})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/q5')
def api_q5():
    """Q5: 各档口营业额排名"""
    try:
        data = revenue_by_stall[['name', '金额']].to_dict('records')
        return jsonify({'status': 'success', 'data': data})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/q6')
def api_q6():
    """Q6: 卖得多但浪费也多的菜品"""
    try:
        return jsonify({'status': 'success', 'data': high_waste_sales.to_dict('records')})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e), 'traceback': traceback.format_exc()}), 500

@app.route('/api/debug')
def api_debug():
    """调试接口 - 查看所有数据摘要"""
    try:
        return jsonify({
            'status': 'success',
            'data_summary': {
                'orders_count': len(orders),
                'order_items_count': len(order_items),
                'dishes_count': len(dishes),
                'stalls_count': len(stalls),
                'waste_records_count': len(waste),
                'meal_periods': orders['meal_period'].unique().tolist(),
                'total_revenue': round(total_revenue, 2)
            }
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e), 'traceback': traceback.format_exc()}), 500

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 Flask应用启动...")
    print("="*50)
    print(f"访问地址: http://localhost:5000")
    print(f"调试接口: http://localhost:5000/api/debug")
    print("="*50 + "\n")
    app.run(debug=True, port=5000)
