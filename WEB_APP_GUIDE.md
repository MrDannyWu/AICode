# 基金数据抓取Web应用使用指南

## 概述

本项目新增了一个Web界面，提供基金搜索和数据抓取的可视化操作。支持通过基金代码或名称进行实时搜索，并提供自动完成的下拉菜单。

## 功能特性

### 1. 实时搜索和自动完成
- 支持基金代码搜索（如：110022）
- 支持基金名称搜索（如：易方达消费）
- 实时显示匹配结果的下拉菜单
- 支持键盘导航（上下箭头、回车选择、ESC关闭）

### 2. 基金管理
- 添加多个基金到选择列表
- 可视化显示已选择的基金
- 一键删除不需要的基金
- 清空所有选择

### 3. 数据获取
- 批量获取选中基金的实时数据
- 显示单位净值、累计净值、日增长率等信息
- 美观的卡片式数据展示

## 安装和运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动Web服务

```bash
python web_app.py
```

服务将在 `http://localhost:5000` 启动。

### 3. 访问Web界面

在浏览器中打开：`http://localhost:5000`

## 使用方法

### 基本操作流程

1. **搜索基金**
   - 在输入框中输入基金代码或名称的部分内容
   - 系统会实时显示匹配的基金列表
   - 点击选择需要的基金

2. **管理已选基金**
   - 选择的基金会显示在"已选择的基金"区域
   - 点击基金标签上的 × 可以删除该基金
   - 点击"清空选择"按钮可以删除所有已选基金

3. **获取基金数据**
   - 选择好基金后，点击"获取基金数据"按钮
   - 系统会显示每个基金的详细信息
   - 数据包括净值、增长率、更新时间等

### 键盘快捷键

- **↓** (下箭头): 向下选择搜索结果
- **↑** (上箭头): 向上选择搜索结果
- **Enter**: 选择当前高亮的基金
- **ESC**: 关闭下拉菜单

## API接口

Web应用提供了以下RESTful API接口：

### 1. 搜索基金

**GET** `/api/search?q=<关键词>`

查询参数：
- `q`: 搜索关键词（基金代码或名称）

响应示例：
```json
[
  {
    "code": "110022",
    "name": "易方达消费行业股票",
    "display": "110022 - 易方达消费行业股票"
  }
]
```

### 2. 获取基金信息

**GET** `/api/fund/<fund_code>`

查询参数：
- `detailed`: 是否获取详细信息（可选，默认false）

响应示例：
```json
{
  "fund_code": "110022",
  "fund_name": "易方达消费行业股票",
  "unit_net_value": 3.456,
  "accumulated_net_value": 3.456,
  "daily_growth_rate": 1.23,
  "update_date": "2024-01-01 15:00"
}
```

### 3. 获取历史数据

**GET** `/api/fund/<fund_code>/history?days=<天数>`

查询参数：
- `days`: 获取最近N天的数据（默认30天）

响应示例：
```json
{
  "fund_code": "110022",
  "days": 30,
  "data": [
    {
      "date": "2024-01-01",
      "unit_net_value": 3.456,
      "accumulated_net_value": 3.456,
      "growth_rate": 1.23
    }
  ]
}
```

### 4. 添加自定义基金

**POST** `/api/funds/add`

请求体：
```json
{
  "code": "123456",
  "name": "自定义基金名称"
}
```

响应示例：
```json
{
  "success": true,
  "fund": {
    "code": "123456",
    "name": "自定义基金名称"
  }
}
```

## 自定义基金列表

### 内置基金列表

Web应用内置了常见的基金列表，包括：
- 主流股票型基金
- 热门ETF基金
- 常见混合型基金
- 知名指数基金

### 添加自定义基金

您可以通过以下方式扩展基金列表：

1. **通过API添加**（推荐）

使用 `/api/funds/add` 接口添加新基金，数据会自动保存到 `custom_funds.json` 文件。

2. **手动创建文件**

在项目根目录创建 `custom_funds.json` 文件：

```json
[
  {
    "code": "123456",
    "name": "自定义基金名称"
  },
  {
    "code": "234567",
    "name": "另一个基金"
  }
]
```

## 技术架构

### 后端
- **Flask**: Web框架
- **FundScraper**: 基金数据抓取模块
- **RESTful API**: 提供数据接口

### 前端
- **原生JavaScript**: 无需额外框架
- **CSS3**: 现代化UI设计
- **Fetch API**: 异步数据请求

### 特性
- 响应式设计，支持移动端
- 实时搜索，防抖优化
- 键盘导航支持
- 本地存储基金选择

## 配置选项

### 修改服务端口

编辑 `web_app.py` 文件的最后一行：

```python
app.run(debug=True, host='0.0.0.0', port=5000)  # 修改 port 参数
```

### 修改请求超时和延迟

在 `web_app.py` 中修改 FundScraper 初始化参数：

```python
scraper = FundScraper(timeout=10, delay=0.5)
```

- `timeout`: 请求超时时间（秒）
- `delay`: 请求之间的延迟时间（秒）

## 故障排除

### 1. 无法找到基金

**问题**: 搜索时找不到想要的基金

**解决方案**:
- 检查基金代码是否正确
- 尝试使用基金名称的部分内容搜索
- 通过 API 或手动添加自定义基金到列表

### 2. 获取数据失败

**问题**: 点击"获取基金数据"后显示错误

**解决方案**:
- 检查网络连接
- 某些基金可能不支持实时估值API，系统会自动尝试备用数据源
- 查看浏览器控制台和服务器日志了解详细错误信息

### 3. 端口被占用

**问题**: 启动服务时提示端口5000被占用

**解决方案**:
```bash
# 方法1: 修改端口号（见配置选项）
# 方法2: 关闭占用端口的进程
lsof -ti:5000 | xargs kill -9
```

## 开发和扩展

### 添加新的API接口

在 `web_app.py` 中添加新的路由：

```python
@app.route('/api/your-endpoint', methods=['GET', 'POST'])
def your_function():
    # 实现逻辑
    return jsonify(result)
```

### 修改前端样式

编辑 `templates/index.html` 中的 `<style>` 标签内容。

### 添加新功能

1. 后端：在 `web_app.py` 中添加新的路由和功能
2. 前端：在 `templates/index.html` 中添加HTML结构和JavaScript逻辑

## 生产环境部署

### 使用Gunicorn（推荐）

```bash
# 安装Gunicorn
pip install gunicorn

# 启动服务
gunicorn -w 4 -b 0.0.0.0:5000 web_app:app
```

参数说明：
- `-w 4`: 使用4个工作进程
- `-b 0.0.0.0:5000`: 绑定地址和端口

### 使用Nginx反向代理

Nginx配置示例：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 安全建议

1. **生产环境关闭调试模式**
   ```python
   app.run(debug=False, host='0.0.0.0', port=5000)
   ```

2. **添加请求限制**
   - 使用 Flask-Limiter 限制API请求频率
   - 防止滥用和恶意请求

3. **配置HTTPS**
   - 在生产环境使用SSL证书
   - 保护数据传输安全

4. **设置访问控制**
   - 如果是内部使用，限制访问IP
   - 添加身份验证机制

## 许可证

与主项目保持一致。

## 贡献

欢迎提交问题和改进建议！
