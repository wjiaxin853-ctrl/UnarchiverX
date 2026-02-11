#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
重新生成完整的嵌套压缩包测试数据
支持嵌套层数限制功能测试
"""

import os
import zipfile
import tarfile
import gzip
import bz2
import lzma
import shutil
import subprocess
import py7zr

def create_nested_zip(levels, output_path):
    """创建ZIP格式的嵌套压缩包"""
    temp_dir = f"temp_zip_{levels}"
    os.makedirs(temp_dir, exist_ok=True)

    # 创建最内层文件
    current_file = os.path.join(temp_dir, f"level_{levels}_info.txt")
    with open(current_file, 'w', encoding='utf-8') as f:
        f.write(f"这是第{levels}层压缩包\nLevel {levels} archive\n嵌套层数限制测试文件")

    # 逐层创建ZIP，从内到外
    for level in range(levels, 0, -1):
        zip_path = os.path.join(temp_dir, f"inner_{level}.zip")
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.write(current_file, os.path.basename(current_file))

        os.remove(current_file)
        current_file = zip_path

    # 移动最终文件到目标位置
    shutil.move(current_file, output_path)
    shutil.rmtree(temp_dir, ignore_errors=True)
    return True

def create_nested_tar(levels, output_path):
    """创建TAR格式的嵌套压缩包"""
    temp_dir = f"temp_tar_{levels}"
    os.makedirs(temp_dir, exist_ok=True)

    # 创建最内层文件
    current_file = os.path.join(temp_dir, f"level_{levels}_info.txt")
    with open(current_file, 'w', encoding='utf-8') as f:
        f.write(f"这是第{levels}层压缩包\nLevel {levels} archive\n嵌套层数限制测试文件")

    # 逐层创建TAR，从内到外
    for level in range(levels, 0, -1):
        tar_path = os.path.join(temp_dir, f"inner_{level}.tar")
        with tarfile.open(tar_path, 'w') as tf:
            tf.add(current_file, arcname=os.path.basename(current_file))

        os.remove(current_file)
        current_file = tar_path

    # 移动最终文件到目标位置
    shutil.move(current_file, output_path)
    shutil.rmtree(temp_dir, ignore_errors=True)
    return True

def create_nested_tar_gz(levels, output_path):
    """创建TAR.GZ格式的嵌套压缩包"""
    temp_dir = f"temp_tar_gz_{levels}"
    os.makedirs(temp_dir, exist_ok=True)

    # 创建最内层文件
    current_file = os.path.join(temp_dir, f"level_{levels}_info.txt")
    with open(current_file, 'w', encoding='utf-8') as f:
        f.write(f"这是第{levels}层压缩包\nLevel {levels} archive\n嵌套层数限制测试文件")

    # 逐层创建TAR.GZ，从内到外
    for level in range(levels, 0, -1):
        tar_path = os.path.join(temp_dir, f"temp_{level}.tar")
        with tarfile.open(tar_path, 'w') as tf:
            tf.add(current_file, arcname=os.path.basename(current_file))

        gz_path = os.path.join(temp_dir, f"inner_{level}.tar.gz")
        with open(tar_path, 'rb') as f_in:
            with gzip.open(gz_path, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)

        os.remove(current_file)
        os.remove(tar_path)
        current_file = gz_path

    # 移动最终文件到目标位置
    shutil.move(current_file, output_path)
    shutil.rmtree(temp_dir, ignore_errors=True)
    return True

def create_nested_7z(levels, output_path):
    """创建7z格式的嵌套压缩包"""
    temp_dir = f"temp_7z_{levels}"
    os.makedirs(temp_dir, exist_ok=True)

    # 创建最内层文件
    current_file = os.path.join(temp_dir, f"level_{levels}_info.txt")
    with open(current_file, 'w', encoding='utf-8') as f:
        f.write(f"这是第{levels}层压缩包\nLevel {levels} archive\n嵌套层数限制测试文件")

    # 逐层创建7z，从内到外
    for level in range(levels, 0, -1):
        archive_path = os.path.join(temp_dir, f"inner_{level}.7z")

        try:
            # 使用py7zr创建7z文件
            with py7zr.SevenZipFile(archive_path, 'w') as archive:
                archive.write(current_file, os.path.basename(current_file))
        except Exception as e:
            print(f"7z压缩失败: {e}")
            shutil.rmtree(temp_dir, ignore_errors=True)
            return False

        os.remove(current_file)
        current_file = archive_path

    # 移动最终文件到目标位置
    shutil.move(current_file, output_path)
    shutil.rmtree(temp_dir, ignore_errors=True)
    return True

def create_single_layer_format(levels, output_path, format_type):
    """创建单层压缩格式的嵌套压缩包"""
    temp_dir = f"temp_{format_type}_{levels}"
    os.makedirs(temp_dir, exist_ok=True)

    # 创建内层ZIP文件
    current_file = os.path.join(temp_dir, f"inner_{levels}.zip")
    with zipfile.ZipFile(current_file, 'w', zipfile.ZIP_DEFLATED) as zf:
        txt_content = f"这是第{levels}层压缩包\nLevel {levels} archive\n嵌套层数限制测试文件"
        txt_file = os.path.join(temp_dir, f"level_{levels}_info.txt")
        with open(txt_file, 'w', encoding='utf-8') as f:
            f.write(txt_content)
        zf.write(txt_file, os.path.basename(txt_file))
        os.remove(txt_file)

    # 从内到外逐层创建ZIP（除了最外层）
    for level in range(levels-1, 1, -1):
        zip_path = os.path.join(temp_dir, f"temp_{level}.zip")
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.write(current_file, os.path.basename(current_file))

        os.remove(current_file)
        current_file = zip_path

    # 最外层使用单层压缩格式
    try:
        if format_type == 'gz':
            with open(current_file, 'rb') as f_in:
                with gzip.open(output_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
        elif format_type == 'bz':
            with open(current_file, 'rb') as f_in:
                with bz2.open(output_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
        elif format_type == 'bz2':
            with open(current_file, 'rb') as f_in:
                with bz2.open(output_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
        elif format_type == 'xz':
            with open(current_file, 'rb') as f_in:
                with lzma.open(output_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
        elif format_type == 'gzip':
            with open(current_file, 'rb') as f_in:
                with gzip.open(output_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)

        shutil.rmtree(temp_dir, ignore_errors=True)
        return True
    except Exception as e:
        shutil.rmtree(temp_dir, ignore_errors=True)
        print(f"创建{format_type} {levels}层失败: {e}")
        return False

def generate_all_test_data():
    """生成所有格式的测试数据"""
    print("🚀 开始重新生成完整的测试数据...")

    base_dir = os.getcwd()

    # 格式配置
    formats = {
        'zip': ('zip', create_nested_zip),
        'tar': ('tar', create_nested_tar),
        'tar.gz': ('tar.gz', create_nested_tar_gz),
        '7z': ('7z', create_nested_7z),
        'gz': ('gz', create_single_layer_format),
        'bz': ('bz', create_single_layer_format),
        'bz2': ('bz2', create_single_layer_format),
        'xz': ('xz', create_single_layer_format),
        'gzip': ('gz', create_single_layer_format),
    }

    total_success = 0
    total_files = 0

    for format_name, (extension, creator_func) in formats.items():
        print(f"\n📁 处理 {format_name} 格式...")

        format_dir = os.path.join(base_dir, format_name)
        if not os.path.exists(format_dir):
            print(f"  ❌ 目录不存在: {format_dir}")
            continue

        format_success = 0
        for level in range(1, 7):  # 生成1-6层
            output_path = os.path.join(format_dir, f"{level}层.{extension}")
            total_files += 1

            try:
                if format_name in ['zip', 'tar', 'tar.gz', '7z']:
                    success = creator_func(level, output_path)
                else:
                    success = creator_func(level, output_path, format_name)

                if success and os.path.exists(output_path):
                    format_success += 1
                    size = os.path.getsize(output_path)
                    print(f"  ✅ {level}层.{extension} ({size} bytes)")
                else:
                    print(f"  ❌ {level}层.{extension} 生成失败")
            except Exception as e:
                print(f"  ❌ {level}层.{extension} 异常: {e}")

        print(f"  📊 {format_name}: {format_success}/6 成功")
        total_success += format_success

    print(f"\n🎉 测试数据生成完成！")
    print(f"📈 总计: {total_success}/{total_files} 成功")

    # 统计所有生成的文件
    print(f"\n📋 生成的文件统计:")
    for format_name, (extension, _) in formats.items():
        format_dir = os.path.join(base_dir, format_name)
        if os.path.exists(format_dir):
            files = [f for f in os.listdir(format_dir) if f.endswith(extension)]
            print(f"  {format_name}: {len(files)} 个文件")
            for f in sorted(files):
                file_path = os.path.join(format_dir, f)
                size = os.path.getsize(file_path)
                print(f"    - {f} ({size} bytes)")

    return total_success == total_files

def create_test_guide():
    """创建测试指南"""
    guide_content = """# 嵌套压缩包测试指南

## 📊 生成的测试文件

### 压缩格式 (9种)
- **zip**: 支持完整嵌套的ZIP格式
- **tar**: 支持完整嵌套的TAR格式
- **tar.gz**: 支持完整嵌套的TAR.GZ格式
- **7z**: 支持完整嵌套的7z格式
- **gz**: 单层压缩格式 (外层GZ + 内层ZIP)
- **bz**: 单层压缩格式 (外层BZ + 内层ZIP)
- **bz2**: 单层压缩格式 (外层BZ2 + 内层ZIP)
- **xz**: 单层压缩格式 (外层XZ + 内层ZIP)
- **gzip**: 单层压缩格式 (外层GZ + 内层ZIP)

### 嵌套层数限制配置
- **MAX_NESTING_LEVELS = 5** (在main.py中)
- 超过5层的压缩包会在第5层停止解压
- 第6层及以后的压缩包保持压缩状态

## 🧪 测试命令

### 推荐测试格式

#### ZIP格式 (最推荐)
```bash
# 5层测试 - 应该正常解压到最内层
python main.py demo/zip/5层.zip

# 6层测试 - 应该在第5层停止，第6层保持压缩
python main.py demo/zip/6层.zip
```

#### TAR.GZ格式
```bash
python main.py demo/tar.gz/4层.tar.gz
python main.py demo/tar.gz/6层.tar.gz
```

#### 7z格式
```bash
python main.py demo/7z/4层.7z
python main.py demo/7z/6层.7z
```

#### 单层压缩格式
```bash
# XZ格式测试
python main.py demo/xz/3层.xz
python main.py demo/xz/6层.xz

# BZ2格式测试
python main.py demo/bz2/4层.bz2
python main.py/demo/bz2/6层.bz2
```

## 📋 预期结果

### 1-5层嵌套
- ✅ 正常解压到最内层
- ✅ 显示嵌套层级日志
- ✅ 找到 `level_X_info.txt` 文件

### 6层及以上嵌套
- ✅ 在第5层停止解压
- ✅ 第6层压缩包保持压缩状态
- ✅ 显示嵌套限制提示

## 🔍 验证方法

### 检查解压结果
```bash
# 检查6层解压后是否还有未解压的压缩文件
find demo/zip/6层 -name "*.zip" -type f

# 检查最内层文件是否正确
find demo/zip/6层 -name "level_*_info.txt"
```

### 预期的6层解压结果
```
demo/zip/6层/
├── inner_2.zip/
│   ├── inner_3.zip/
│   │   ├── inner_4.zip/
│   │   │   ├── inner_5.zip/
│   │   │   │   └── inner_6.zip  # ← 保持压缩状态
│   │   │   └── level_5_info.txt
│   │   └── level_4_info.txt
│   └── level_2_info.txt
```

## 🎯 功能特点

### ✅ 已实现功能
1. **嵌套层数限制**: 超过MAX_NESTING_LEVELS时停止解压
2. **智能识别**: 自动识别各种压缩格式
3. **层级日志**: 显示进入/退出每一层的日志
4. **错误处理**: 解压失败时的友好处理
5. **多格式支持**: 支持9种常见压缩格式

### 🔧 配置选项
在 `main.py` 中可以修改：
```python
MAX_NESTING_LEVELS = 5  # 修改这个值来调整最大嵌套层数
```
"""

    guide_path = os.path.join(os.getcwd(), 'TEST_GUIDE.md')
    with open(guide_path, 'w', encoding='utf-8') as f:
        f.write(guide_content)
    print(f"\n📄 测试指南已创建: {guide_path}")

def main():
    """主函数"""
    print("🔄 重新生成所有嵌套压缩包测试数据...")

    if generate_all_test_data():
        create_test_guide()
        print(f"\n✅ 所有测试数据重新生成成功！")
        print(f"\n📋 下一步操作:")
        print(f"  1. 测试5层: python main.py demo/zip/5层.zip")
        print(f"  2. 测试6层: python main.py demo/zip/6层.zip")
        print(f"  3. 验证第6层保持压缩状态")
    else:
        print(f"\n❌ 测试数据生成失败")

if __name__ == "__main__":
    main()