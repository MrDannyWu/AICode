#!/usr/bin/env python3
"""
Web应用快速启动脚本
自动检查依赖并启动Web服务
"""

import sys
import subprocess
import os

def check_dependencies():
    """检查是否安装了所需的依赖"""
    required_packages = {
        'flask': 'Flask',
        'requests': 'requests',
        'bs4': 'beautifulsoup4',
        'lxml': 'lxml',
        'pandas': 'pandas'
    }
    
    missing_packages = []
    
    for module_name, package_name in required_packages.items():
        try:
            __import__(module_name)
        except ImportError:
            missing_packages.append(package_name)
    
    return missing_packages

def install_dependencies():
    """安装缺失的依赖"""
    print("检测到缺失的依赖包，正在自动安装...")
    print("=" * 60)
    
    try:
        subprocess.check_call([
            sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
        ])
        print("=" * 60)
        print("✓ 依赖安装完成！")
        return True
    except subprocess.CalledProcessError:
        print("✗ 依赖安装失败！")
        print("请手动运行: pip install -r requirements.txt")
        return False

def start_web_app():
    """启动Web应用"""
    print("\n" + "=" * 60)
    print("🚀 启动基金数据抓取Web应用")
    print("=" * 60)
    print("\n访问地址: http://localhost:5000")
    print("按 Ctrl+C 停止服务\n")
    print("=" * 60 + "\n")
    
    try:
        # 导入并运行Web应用
        from web_app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n\n" + "=" * 60)
        print("服务已停止")
        print("=" * 60)
    except Exception as e:
        print(f"\n启动失败: {e}")
        sys.exit(1)

def main():
    """主函数"""
    print("=" * 60)
    print("基金数据抓取Web应用 - 快速启动")
    print("=" * 60)
    
    # 检查依赖
    print("\n检查依赖包...")
    missing = check_dependencies()
    
    if missing:
        print(f"缺失的依赖包: {', '.join(missing)}")
        
        # 询问是否自动安装
        response = input("\n是否自动安装缺失的依赖？(y/n, 默认: y): ").strip().lower()
        
        if response in ['', 'y', 'yes']:
            if not install_dependencies():
                sys.exit(1)
        else:
            print("\n请手动安装依赖:")
            print("  pip install -r requirements.txt")
            sys.exit(1)
    else:
        print("✓ 所有依赖已安装")
    
    # 启动Web应用
    start_web_app()

if __name__ == '__main__':
    main()
