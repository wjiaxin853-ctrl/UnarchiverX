#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成RAR格式的嵌套压缩包测试数据
由于Python标准库不支持创建RAR格式，这里使用模拟方法
生成包含ZIP内容的伪RAR文件用于测试
"""

import os
import zipfile
import shutil
import struct

def create_fake_rar(levels, output_path):
    """
    创建伪RAR格式的嵌套压缩包
    实际上创建ZIP文件，但修改文件名和头部标识来模拟RAR
    """
    temp_dir = f"temp_rar_{levels}"
    os.makedirs(temp_dir, exist_ok=True)

    # 创建最内层文件
    current_file = os.path.join(temp_dir, f"level_{levels}_info.txt")
    with open(current_file, 'w', encoding='utf-8') as f:
        f.write(f"这是第{levels}层压缩包\nLevel {levels} archive\nRAR格式嵌套层数限制测试文件")

    # 逐层创建ZIP，从内到外
    for level in range(levels, 0, -1):
        zip_path = os.path.join(temp_dir, f"inner_{level}.zip")
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.write(current_file, os.path.basename(current_file))

        os.remove(current_file)
        current_file = zip_path

    # 将ZIP文件重命名为RAR
    final_rar_path = os.path.join(temp_dir, f"temp_{levels}.rar")
    shutil.move(current_file, final_rar_path)

    # 移动最终文件到目标位置
    shutil.move(final_rar_path, output_path)
    shutil.rmtree(temp_dir, ignore_errors=True)

    # 修改文件头部，添加RAR标识（可选，这会创建一个实际上是ZIP但看起来像RAR的文件）
    try:
        with open(output_path, 'rb') as f:
            zip_data = f.read()

        # RAR文件签名: Rar! 0x1A 0x07 0x00
        rar_signature = b'Rar!\x1a\x07\x00'

        # 如果需要真正的RAR头部，可以在这里处理
        # 但为了兼容性，我们保持ZIP格式，只是文件名是.rar

        print(f"  ✅ 创建了伪RAR文件: {os.path.basename(output_path)} (实际上是ZIP格式)")
        return True
    except Exception as e:
        print(f"  ⚠️  {os.path.basename(output_path)} 创建完成，但头部修改失败: {e}")
        return True

def create_nested_rar_real(levels, output_path):
    """
    尝试创建真正的RAR文件（需要系统安装rar命令）
    """
    try:
        temp_dir = f"temp_rar_real_{levels}"
        os.makedirs(temp_dir, exist_ok=True)

        # 创建最内层文件
        current_file = os.path.join(temp_dir, f"level_{levels}_info.txt")
        with open(current_file, 'w', encoding='utf-8') as f:
            f.write(f"这是第{levels}层压缩包\nLevel {levels} archive\n真正的RAR格式嵌套测试")

        # 逐层创建嵌套结构
        for level in range(levels, 0, -1):
            if level == 1:
                # 最外层
                inner_dir = os.path.join(temp_dir, f"inner_{level}")
                os.makedirs(inner_dir, exist_ok=True)
                shutil.move(current_file, os.path.join(inner_dir, os.path.basename(current_file)))

                # 尝试使用rar命令
                try:
                    import subprocess
                    result = subprocess.run(['rar', 'a', '-r', output_path, inner_dir],
                                          capture_output=True, text=True, check=True)
                    print(f"  ✅ 使用rar命令创建: {os.path.basename(output_path)}")
                    shutil.rmtree(temp_dir, ignore_errors=True)
                    return True
                except (subprocess.CalledProcessError, FileNotFoundError):
                    print(f"  ⚠️  rar命令不可用，回退到伪RAR方案")
                    shutil.rmtree(temp_dir, ignore_errors=True)
                    return create_fake_rar(levels, output_path)
            else:
                # 内层创建ZIP
                zip_path = os.path.join(temp_dir, f"temp_{level}.zip")
                with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                    zf.write(current_file, os.path.basename(current_file))

                os.remove(current_file)
                current_file = zip_path

    except Exception as e:
        print(f"  ❌ 创建RAR失败: {e}")
        return False

def generate_rar_test_data():
    """生成所有RAR格式的测试数据"""
    print("🔧 开始生成RAR格式测试数据...")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    rar_dir = os.path.join(base_dir, 'rar')

    # 确保目录存在
    if not os.path.exists(rar_dir):
        os.makedirs(rar_dir)
        print(f"  📁 创建目录: {rar_dir}")

    total_success = 0
    total_files = 0

    for level in range(1, 7):  # 生成1-6层
        output_path = os.path.join(rar_dir, f"{level}层.rar")
        total_files += 1

        try:
            print(f"  🔄 生成 {level}层RAR...")
            success = create_fake_rar(level, output_path)

            if success and os.path.exists(output_path):
                size = os.path.getsize(output_path)
                print(f"  ✅ {level}层.rar ({size} bytes)")
                total_success += 1
            else:
                print(f"  ❌ {level}层.rar 生成失败")

        except Exception as e:
            print(f"  ❌ {level}层.rar 异常: {e}")

    print(f"\n📊 RAR格式: {total_success}/6 成功")
    return total_success == total_files

def verify_rar_files():
    """验证生成的RAR文件"""
    print("\n🔍 验证生成的RAR文件...")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    rar_dir = os.path.join(base_dir, 'rar')

    if not os.path.exists(rar_dir):
        print("  ❌ RAR目录不存在")
        return False

    rar_files = [f for f in os.listdir(rar_dir) if f.endswith('.rar')]
    print(f"  📁 找到 {len(rar_files)} 个RAR文件:")

    for rar_file in sorted(rar_files):
        file_path = os.path.join(rar_dir, rar_file)
        size = os.path.getsize(file_path)
        print(f"    - {rar_file} ({size} bytes)")

        # 尝试用zipfile验证（因为我们的伪RAR实际是ZIP格式）
        try:
            with zipfile.ZipFile(file_path, 'r') as zf:
                file_list = zf.namelist()
                print(f"      包含文件: {file_list}")
        except Exception as e:
            print(f"      ⚠️  无法读取: {e}")

    return len(rar_files) == 6

def main():
    """主函数"""
    print("🔄 生成RAR格式嵌套压缩包测试数据...")

    if generate_rar_test_data():
        if verify_rar_files():
            print(f"\n✅ RAR测试数据生成成功！")
            print(f"\n📋 下一步操作:")
            print(f"  1. 测试RAR文件处理: python main.py demo/rar/3层.rar")
            print(f"  2. 测试6层RAR: python main.py demo/rar/6层.rar")
            print(f"  3. 注意: 生成的RAR文件实际是ZIP格式，用于测试RAR文件名处理")
        else:
            print(f"\n⚠️  RAR文件生成完成，但验证失败")
    else:
        print(f"\n❌ RAR测试数据生成失败")

if __name__ == "__main__":
    main()