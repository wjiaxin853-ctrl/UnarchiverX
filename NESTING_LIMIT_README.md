# 嵌套层数限制功能说明

## 功能概述

在 `main.py` 中新增了嵌套解压层数限制功能，防止过度递归解压压缩包。

## 新增配置参数

```python
MAX_NESTING_LEVELS = 5  # 最大嵌套层数限制，0表示无限制
```

- **默认值**: 5层
- **设置为0**: 无限制（与原版本行为相同）
- **设置为正数**: 限制最大嵌套层数

## 新增功能特性

### 1. 嵌套层级跟踪
- 实时跟踪当前解压深度
- 显示进入和退出每一层的日志信息

### 2. 智能限制检查
- 在进入新的嵌套层级前检查限制
- 达到限制时自动停止继续解压
- 输出清晰的限制提示信息

### 3. 日志输出示例
```
🚀 开始处理: example.zip
📂 进入第 1 层嵌套: inner.zip
📂 进入第 2 层嵌套: deeper.zip
⚠️  已达到最大嵌套层数限制 (5层)，停止继续解压
🛑 当前嵌套深度: 5，最大允许: 5
📤 退出第 2 层嵌套: deeper.zip
📤 退出第 1 层嵌套: inner.zip
```

## 新增函数

### `check_nesting_limit()`
检查是否达到嵌套层数限制。

### `enter_nesting_level(file_path)`
进入新的嵌套层级，更新深度计数器。

### `exit_nesting_level()`
退出当前嵌套层级，更新深度计数器。

### `reset_nesting_level()`
重置嵌套层级计数器，在处理新文件时调用。

## 使用方法

### 基本使用
```bash
python main.py compressed_file.zip
```

### 批量处理
```bash
python main.py folder_with_archives/
```

### 修改嵌套限制
在 `main.py` 中修改 `MAX_NESTING_LEVELS` 的值：
```python
MAX_NESTING_LEVELS = 3  # 限制为3层
MAX_NESTING_LEVELS = 0  # 无限制
```

## 测试文件

项目包含以下测试文件：

### demo/ 目录
包含11种压缩格式的嵌套测试文件（1-6层）：
- zip/, rar/, 7z/, gz/, bz/, tar.gz/, tar/, bz2/, xz/, gzip/

### test_nesting.py
用于创建7层嵌套ZIP测试文件的脚本：
```bash
python test_nesting.py
python main.py nesting_test/level_1.zip
```

## 兼容性

- ✅ 完全向后兼容原版本功能
- ✅ 支持所有原有压缩格式
- ✅ 不影响单层解压性能
- ✅ 可配置为无限制模式

## 预期行为

- **1-5层嵌套**: 正常解压到最内层
- **超过5层**: 在第5层停止，显示限制提示
- **无限制模式**: 与原版本行为相同

## 注意事项

1. 嵌套层数只对递归解压有效，不影响主压缩包的解压
2. 每个独立文件的解压过程都会重置层级计数器
3. 建议根据实际需要设置合适的限制值，避免过深的递归