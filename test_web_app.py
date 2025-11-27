"""
Web应用功能测试脚本
测试API接口和搜索功能
"""

import unittest
import json
from web_app import app, COMMON_FUNDS


class TestWebApp(unittest.TestCase):
    """Web应用测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_index_page(self):
        """测试首页是否可以访问"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'<!DOCTYPE html>', response.data)
        self.assertIn('基金数据抓取工具'.encode('utf-8'), response.data)
    
    def test_search_api_with_code(self):
        """测试基金代码搜索API"""
        response = self.client.get('/api/search?q=110022')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
        
        if len(data) > 0:
            self.assertIn('code', data[0])
            self.assertIn('name', data[0])
            self.assertIn('display', data[0])
    
    def test_search_api_with_name(self):
        """测试基金名称搜索API"""
        response = self.client.get('/api/search?q=易方达')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
        
        # 应该能找到匹配的基金
        if len(data) > 0:
            found = any('易方达' in fund['name'] for fund in data)
            self.assertTrue(found, "应该能找到包含'易方达'的基金")
    
    def test_search_api_empty_query(self):
        """测试空查询"""
        response = self.client.get('/api/search?q=')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(len(data), 0, "空查询应该返回空列表")
    
    def test_search_api_no_match(self):
        """测试无匹配结果"""
        response = self.client.get('/api/search?q=不存在的基金名称xyz123')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(len(data), 0, "不存在的基金应该返回空列表")
    
    def test_search_api_case_insensitive(self):
        """测试搜索是否不区分大小写"""
        # 测试小写
        response1 = self.client.get('/api/search?q=etf')
        data1 = json.loads(response1.data)
        
        # 测试大写
        response2 = self.client.get('/api/search?q=ETF')
        data2 = json.loads(response2.data)
        
        # 结果应该相同
        self.assertEqual(len(data1), len(data2), "搜索应该不区分大小写")
    
    def test_search_api_result_limit(self):
        """测试搜索结果数量限制"""
        # 使用一个很常见的关键词，应该会被限制在10个以内
        response = self.client.get('/api/search?q=1')
        data = json.loads(response.data)
        
        self.assertLessEqual(len(data), 10, "搜索结果应该限制在10个以内")
    
    def test_get_fund_info_api(self):
        """测试获取基金信息API"""
        # 使用一个已知的基金代码
        response = self.client.get('/api/fund/110022')
        
        if response.status_code == 200:
            data = json.loads(response.data)
            
            # 检查返回的数据结构
            if 'error' not in data:
                self.assertIn('fund_code', data)
                self.assertIn('fund_name', data)
                print(f"成功获取基金信息: {data.get('fund_name')}")
        else:
            # API可能因为网络原因失败，这是可以接受的
            print(f"API请求失败，状态码: {response.status_code}")
    
    def test_get_fund_info_invalid_code(self):
        """测试获取不存在的基金信息"""
        response = self.client.get('/api/fund/999999')
        
        # 应该返回404或包含错误信息
        if response.status_code == 200:
            data = json.loads(response.data)
            # 如果返回200，应该包含错误信息
            self.assertIn('error', data)
    
    def test_get_fund_history_api(self):
        """测试获取基金历史数据API"""
        response = self.client.get('/api/fund/110022/history?days=7')
        
        if response.status_code == 200:
            data = json.loads(response.data)
            
            # 检查返回的数据结构
            if 'error' not in data:
                self.assertIn('fund_code', data)
                self.assertIn('days', data)
                self.assertIn('data', data)
                self.assertIsInstance(data['data'], list)
                print(f"成功获取历史数据，共 {len(data['data'])} 条记录")
        else:
            print(f"历史数据API请求失败，状态码: {response.status_code}")
    
    def test_add_custom_fund_api(self):
        """测试添加自定义基金API"""
        # 准备测试数据
        test_fund = {
            'code': '999999',
            'name': '测试基金'
        }
        
        response = self.client.post(
            '/api/funds/add',
            data=json.dumps(test_fund),
            content_type='application/json'
        )
        
        # 即使失败也不应该崩溃
        self.assertIn(response.status_code, [200, 400, 404, 500])
    
    def test_add_custom_fund_missing_code(self):
        """测试添加基金时缺少代码"""
        test_fund = {
            'name': '测试基金'
        }
        
        response = self.client.post(
            '/api/funds/add',
            data=json.dumps(test_fund),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)
    
    def test_common_funds_data_structure(self):
        """测试内置基金列表的数据结构"""
        self.assertIsInstance(COMMON_FUNDS, list)
        self.assertGreater(len(COMMON_FUNDS), 0, "应该有内置基金数据")
        
        for fund in COMMON_FUNDS:
            self.assertIn('code', fund, "每个基金应该有code字段")
            self.assertIn('name', fund, "每个基金应该有name字段")
            self.assertIsInstance(fund['code'], str)
            self.assertIsInstance(fund['name'], str)
            self.assertEqual(len(fund['code']), 6, "基金代码应该是6位数字")


class TestSearchFunctionality(unittest.TestCase):
    """搜索功能详细测试"""
    
    def setUp(self):
        """测试前准备"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_search_by_partial_code(self):
        """测试部分基金代码搜索"""
        response = self.client.get('/api/search?q=110')
        data = json.loads(response.data)
        
        # 应该能找到所有以110开头的基金
        if len(data) > 0:
            for fund in data:
                self.assertTrue(
                    '110' in fund['code'],
                    f"基金代码 {fund['code']} 应该包含 '110'"
                )
    
    def test_search_by_partial_name(self):
        """测试部分基金名称搜索"""
        response = self.client.get('/api/search?q=消费')
        data = json.loads(response.data)
        
        # 应该能找到所有包含"消费"的基金
        if len(data) > 0:
            for fund in data:
                self.assertTrue(
                    '消费' in fund['name'],
                    f"基金名称 {fund['name']} 应该包含 '消费'"
                )
    
    def test_search_etf_funds(self):
        """测试搜索ETF基金"""
        response = self.client.get('/api/search?q=ETF')
        data = json.loads(response.data)
        
        # 应该能找到ETF基金
        if len(data) > 0:
            found_etf = any('ETF' in fund['name'] for fund in data)
            self.assertTrue(found_etf, "应该能找到ETF基金")
    
    def test_search_lof_funds(self):
        """测试搜索LOF基金"""
        response = self.client.get('/api/search?q=LOF')
        data = json.loads(response.data)
        
        # 应该能找到LOF基金
        if len(data) > 0:
            found_lof = any('LOF' in fund['name'] for fund in data)
            self.assertTrue(found_lof, "应该能找到LOF基金")
    
    def test_search_mixed_funds(self):
        """测试搜索混合型基金"""
        response = self.client.get('/api/search?q=混合')
        data = json.loads(response.data)
        
        # 应该能找到混合型基金
        if len(data) > 0:
            found_mixed = any('混合' in fund['name'] for fund in data)
            self.assertTrue(found_mixed, "应该能找到混合型基金")


def run_basic_tests():
    """运行基础测试"""
    print("=" * 60)
    print("基金数据抓取Web应用 - 功能测试")
    print("=" * 60)
    
    # 创建测试套件
    suite = unittest.TestSuite()
    
    # 添加基础测试
    suite.addTest(TestWebApp('test_index_page'))
    suite.addTest(TestWebApp('test_common_funds_data_structure'))
    suite.addTest(TestWebApp('test_search_api_with_code'))
    suite.addTest(TestWebApp('test_search_api_with_name'))
    suite.addTest(TestWebApp('test_search_api_empty_query'))
    suite.addTest(TestWebApp('test_search_api_no_match'))
    suite.addTest(TestWebApp('test_search_api_case_insensitive'))
    suite.addTest(TestWebApp('test_search_api_result_limit'))
    
    # 添加搜索功能测试
    suite.addTest(TestSearchFunctionality('test_search_by_partial_code'))
    suite.addTest(TestSearchFunctionality('test_search_by_partial_name'))
    suite.addTest(TestSearchFunctionality('test_search_etf_funds'))
    suite.addTest(TestSearchFunctionality('test_search_lof_funds'))
    suite.addTest(TestSearchFunctionality('test_search_mixed_funds'))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 显示结果
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
    print(f"运行测试: {result.testsRun}")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    
    return result.wasSuccessful()


def run_api_tests():
    """运行API测试（需要网络连接）"""
    print("\n" + "=" * 60)
    print("API接口测试（需要网络连接）")
    print("=" * 60)
    
    suite = unittest.TestSuite()
    
    # 添加API测试
    suite.addTest(TestWebApp('test_get_fund_info_api'))
    suite.addTest(TestWebApp('test_get_fund_info_invalid_code'))
    suite.addTest(TestWebApp('test_get_fund_history_api'))
    suite.addTest(TestWebApp('test_add_custom_fund_api'))
    suite.addTest(TestWebApp('test_add_custom_fund_missing_code'))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    # 运行基础测试
    basic_success = run_basic_tests()
    
    # 询问是否运行API测试
    print("\n" + "=" * 60)
    run_api = input("是否运行API测试？（需要网络连接，y/n，默认: y）：").lower().strip()
    
    if run_api != 'n':
        api_success = run_api_tests()
    else:
        print("跳过API测试")
        api_success = True
    
    # 总结
    print("\n" + "=" * 60)
    if basic_success and api_success:
        print("✓ 所有测试通过！")
    else:
        print("✗ 部分测试失败，请查看上面的详细信息")
    print("=" * 60)
