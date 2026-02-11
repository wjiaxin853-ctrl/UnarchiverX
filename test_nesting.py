#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试嵌套层数限制功能的简单脚本
"""

import os
import zipfile
import shutil

def create_nested_zip_test():
    """创建多级嵌套ZIP文件用于测试"""
    base_dir = "nesting_test"
    if os.path.exists(base_dir):
        shutil.rmtree(base_dir)
    os.makedirs(base_dir)

    # 创建最内层的文件
    deepest_file = os.path.join(base_dir, "deepest.txt")
    with open(deepest_file, 'w', encoding='utf-8') as f:
        f.write("这是最内层的文件，第7层\nLevel 7 file")

    # 逐层创建ZIP压缩包，从内到外
    current_file = deepest_file
    for level in range(7, 0, -1):
        zip_name = os.path.join(base_dir, f"level_{level}.zip")
        with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.write(current_file, os.path.basename(current_file))

        print(f"创建了 level_{level}.zip，包含: {os.path.basename(current_file)}")
        current_file = zip_name

    return os.path.join(base_dir, "level_1.zip")

def main():
    print("=== 创建嵌套ZIP测试文件 ===")
    test_file = create_nested_zip_test()
    print(f"\n测试文件已创建: {test_file}")

    print("\n=== 现在请手动运行以下命令测试 ===")
    print(f"python main.py {test_file}")
    print("\n预期结果：")
    print("- 应该解压到第5层就停止")
    print("- 显示嵌套层级进入和退出的日志")
    print("- 不会继续解压第6层和第7层")

if __name__ == "__main__":
    main()