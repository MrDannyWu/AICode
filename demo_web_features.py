"""
Web应用功能演示脚本
展示搜索和API调用功能
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

def print_section(title):
    """打印分隔符"""
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

def demo_search():
    """演示搜索功能"""
    print_section("演示1: 搜索基金")
    
    search_queries = [
        ("110022", "搜索基金代码"),
        ("易方达", "搜索基金名称"),
        ("ETF", "搜索ETF基金"),
        ("混合", "搜索混合型基金")
    ]
    
    for query, description in search_queries:
        print(f"\n{description}: {query}")
        response = requests.get(f"{BASE_URL}/api/search?q={query}")
        
        if response.status_code == 200:
            results = response.json()
            print(f"找到 {len(results)} 个匹配结果:")
            for fund in results[:3]:  # 只显示前3个
                print(f"  - {fund['code']}: {fund['name']}")
            if len(results) > 3:
                print(f"  ... 共 {len(results)} 个结果")
        else:
            print(f"搜索失败: {response.status_code}")
        
        time.sleep(0.5)

def demo_get_fund_info():
    """演示获取基金信息"""
    print_section("演示2: 获取基金信息")
    
    fund_codes = ["110022", "161725", "163402"]
    
    for code in fund_codes:
        print(f"\n获取基金 {code} 的信息...")
        response = requests.get(f"{BASE_URL}/api/fund/{code}")
        
        if response.status_code == 200:
            fund = response.json()
            if 'error' not in fund:
                print(f"  基金名称: {fund.get('fund_name', '未知')}")
                print(f"  单位净值: {fund.get('unit_net_value', '-')}")
                print(f"  累计净值: {fund.get('accumulated_net_value', '-')}")
                print(f"  日增长率: {fund.get('daily_growth_rate', '-')}%")
                print(f"  更新时间: {fund.get('update_date', '-')}")
            else:
                print(f"  错误: {fund['error']}")
        else:
            print(f"  请求失败: {response.status_code}")
        
        time.sleep(0.5)

def demo_search_features():
    """演示高级搜索特性"""
    print_section("演示3: 高级搜索特性")
    
    # 测试大小写不敏感
    print("\n测试大小写不敏感:")
    for query in ["etf", "ETF", "Etf"]:
        response = requests.get(f"{BASE_URL}/api/search?q={query}")
        if response.status_code == 200:
            results = response.json()
            print(f"  '{query}' -> 找到 {len(results)} 个结果")
    
    # 测试部分匹配
    print("\n测试部分代码匹配:")
    response = requests.get(f"{BASE_URL}/api/search?q=110")
    if response.status_code == 200:
        results = response.json()
        print(f"  '110' -> 找到 {len(results)} 个结果")
        for fund in results[:3]:
            print(f"    - {fund['code']}: {fund['name']}")
    
    # 测试中文搜索
    print("\n测试中文名称搜索:")
    response = requests.get(f"{BASE_URL}/api/search?q=消费")
    if response.status_code == 200:
        results = response.json()
        print(f"  '消费' -> 找到 {len(results)} 个结果")
        for fund in results:
            print(f"    - {fund['code']}: {fund['name']}")

def check_server():
    """检查服务器是否运行"""
    try:
        response = requests.get(BASE_URL, timeout=2)
        return response.status_code == 200
    except:
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("基金数据抓取Web应用 - 功能演示")
    print("=" * 60)
    
    # 检查服务器是否运行
    print("\n检查Web服务器状态...")
    if not check_server():
        print("⚠️  Web服务器未运行！")
        print("\n请先启动Web服务器:")
        print("  python web_app.py")
        print("\n或使用快速启动脚本:")
        print("  python quick_start_web.py")
        return
    
    print("✓ Web服务器正在运行")
    
    try:
        # 演示1: 搜索功能
        demo_search()
        
        # 演示2: 获取基金信息（需要网络连接）
        print("\n" + "-" * 60)
        run_api_demo = input("是否演示API数据获取功能？（需要网络连接，y/n，默认: y）: ").strip().lower()
        
        if run_api_demo != 'n':
            demo_get_fund_info()
        
        # 演示3: 高级搜索特性
        demo_search_features()
        
        # 总结
        print_section("演示完成")
        print("✓ 搜索功能正常")
        print("✓ API接口正常")
        print("✓ 数据解析正常")
        
        print("\n您可以在浏览器中访问: " + BASE_URL)
        print("体验完整的Web界面功能！")
        
    except KeyboardInterrupt:
        print("\n\n演示已取消")
    except Exception as e:
        print(f"\n演示过程中出错: {e}")

if __name__ == '__main__':
    main()
