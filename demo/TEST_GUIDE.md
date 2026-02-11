# 嵌套压缩包测试指南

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
