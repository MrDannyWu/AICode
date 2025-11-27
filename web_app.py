"""
基金数据抓取Web应用
提供Web界面和API接口进行基金搜索和数据抓取
"""

from flask import Flask, render_template, request, jsonify
import json
import os
from typing import List, Dict
from fund_scraper import FundScraper

app = Flask(__name__)

# 常见基金列表（用于搜索自动完成）
# 这个列表可以根据需要扩展
COMMON_FUNDS = [
    {"code": "110022", "name": "易方达消费行业股票"},
    {"code": "161725", "name": "招商中证白酒指数(LOF)A"},
    {"code": "163402", "name": "兴全趋势投资混合(LOF)"},
    {"code": "000001", "name": "华夏成长混合"},
    {"code": "518660", "name": "华泰柏瑞沪深300ETF"},
    {"code": "110011", "name": "易方达中小盘混合"},
    {"code": "519674", "name": "银河创新成长混合"},
    {"code": "270002", "name": "广发稳健增长混合A"},
    {"code": "000248", "name": "汇添富消费行业混合"},
    {"code": "519732", "name": "交银定期支付双息平衡混合"},
    {"code": "163406", "name": "兴全合润混合(LOF)"},
    {"code": "260108", "name": "景顺长城新兴成长混合"},
    {"code": "320007", "name": "诺安成长混合"},
    {"code": "110003", "name": "易方达上证50指数A"},
    {"code": "001938", "name": "中欧时代先锋股票A"},
    {"code": "001156", "name": "申万菱信新能源汽车主题灵活配置混合"},
    {"code": "002190", "name": "农银汇理金穗3个月定期开放债券"},
    {"code": "003745", "name": "广发多元新兴股票"},
    {"code": "005827", "name": "易方达蓝筹精选混合"},
    {"code": "007119", "name": "广发科创主题3年封闭运作灵活配置混合"},
    {"code": "161005", "name": "富国天惠精选成长混合(LOF)A"},
    {"code": "161017", "name": "富国中证500指数增强(LOF)A"},
    {"code": "510300", "name": "华泰柏瑞沪深300ETF"},
    {"code": "510500", "name": "南方中证500ETF"},
    {"code": "512760", "name": "国泰CES半导体芯片行业ETF"},
    {"code": "515030", "name": "华宝中证电子50ETF"},
    {"code": "516160", "name": "南方中证新能源ETF"},
    {"code": "159915", "name": "易方达创业板ETF"},
    {"code": "159919", "name": "嘉实沪深300ETF"},
    {"code": "159928", "name": "汇添富中证主要消费ETF"},
    {"code": "159941", "name": "广发纳指100ETF"},
    {"code": "159992", "name": "南方创业板ETF"},
    {"code": "512690", "name": "鹏华中证酒ETF"},
    {"code": "512010", "name": "易方达沪深300医药卫生ETF"},
    {"code": "512660", "name": "国泰中证军工ETF"},
    {"code": "516970", "name": "广发中证基建工程ETF"},
]


def load_extended_fund_list() -> List[Dict]:
    """
    加载扩展的基金列表
    可以从文件或API加载更多基金
    """
    # 首先返回常见基金列表
    funds = COMMON_FUNDS.copy()
    
    # 如果存在自定义基金列表文件，加载它
    custom_file = 'custom_funds.json'
    if os.path.exists(custom_file):
        try:
            with open(custom_file, 'r', encoding='utf-8') as f:
                custom_funds = json.load(f)
                if isinstance(custom_funds, list):
                    funds.extend(custom_funds)
        except Exception as e:
            print(f"加载自定义基金列表失败: {e}")
    
    return funds


@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/api/search', methods=['GET'])
def search_funds():
    """
    基金搜索API
    根据用户输入的关键词搜索基金代码或名称
    """
    query = request.args.get('q', '').strip()
    
    if not query:
        return jsonify([])
    
    # 获取基金列表
    funds = load_extended_fund_list()
    
    # 搜索匹配的基金
    results = []
    query_lower = query.lower()
    
    for fund in funds:
        code = fund['code']
        name = fund['name']
        
        # 匹配基金代码或名称
        if query_lower in code.lower() or query_lower in name.lower():
            results.append({
                'code': code,
                'name': name,
                'display': f"{code} - {name}"
            })
        
        # 限制返回结果数量
        if len(results) >= 10:
            break
    
    return jsonify(results)


@app.route('/api/fund/<fund_code>', methods=['GET'])
def get_fund_info(fund_code: str):
    """
    获取基金详细信息API
    """
    try:
        scraper = FundScraper(timeout=10, delay=0.5)
        
        # 获取是否需要详细信息
        detailed = request.args.get('detailed', 'false').lower() == 'true'
        
        # 获取基金信息
        fund_data = scraper.scrape_fund(fund_code, detailed=detailed)
        
        if not fund_data:
            return jsonify({'error': f'无法获取基金 {fund_code} 的数据'}), 404
        
        return jsonify(fund_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/fund/<fund_code>/history', methods=['GET'])
def get_fund_history(fund_code: str):
    """
    获取基金历史数据API
    """
    try:
        scraper = FundScraper(timeout=10, delay=0.5)
        
        # 获取天数参数
        days = int(request.args.get('days', 30))
        
        # 获取历史数据
        history_data = scraper.get_fund_history(fund_code, days=days)
        
        if not history_data:
            return jsonify({'error': f'无法获取基金 {fund_code} 的历史数据'}), 404
        
        return jsonify({
            'fund_code': fund_code,
            'days': days,
            'data': history_data
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/funds/add', methods=['POST'])
def add_custom_fund():
    """
    添加自定义基金到列表
    """
    try:
        data = request.get_json()
        code = data.get('code', '').strip()
        name = data.get('name', '').strip()
        
        if not code:
            return jsonify({'error': '基金代码不能为空'}), 400
        
        # 如果没有提供名称，尝试从API获取
        if not name:
            scraper = FundScraper(timeout=10, delay=0.5)
            fund_data = scraper.get_fund_info(code)
            if fund_data:
                name = fund_data.get('fund_name', '')
        
        if not name:
            return jsonify({'error': '无法获取基金名称'}), 400
        
        # 加载现有的自定义基金列表
        custom_file = 'custom_funds.json'
        custom_funds = []
        
        if os.path.exists(custom_file):
            try:
                with open(custom_file, 'r', encoding='utf-8') as f:
                    custom_funds = json.load(f)
            except Exception:
                pass
        
        # 检查是否已存在
        for fund in custom_funds:
            if fund['code'] == code:
                return jsonify({'error': '基金已存在'}), 400
        
        # 添加新基金
        custom_funds.append({'code': code, 'name': name})
        
        # 保存到文件
        with open(custom_file, 'w', encoding='utf-8') as f:
            json.dump(custom_funds, f, ensure_ascii=False, indent=2)
        
        return jsonify({'success': True, 'fund': {'code': code, 'name': name}})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
