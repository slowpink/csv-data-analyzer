# 如何获取通义千问API密钥

## 步骤

### 1. 注册阿里云账号

访问阿里云官网：https://www.aliyun.com/

如果已有账号，直接登录即可。

### 2. 开通DashScope服务

1. 访问 DashScope 控制台：https://dashscope.console.aliyun.com/

2. 登录后会看到"开通DashScope服务"页面

3. 点击"立即开通"（新用户有免费额度）

### 3. 创建API Key

1. 在 DashScope 控制台左侧菜单找到 **"API-KEY管理"**

2. 点击 **"创建新的API-KEY"** 按钮

3. 系统会生成一个API Key，格式类似：`sk-xxxxxxxxxxxxxxxx`

4. **重要**：请立即复制保存，关闭窗口后将无法再次查看完整密钥

### 4. 配置到项目中

编辑 `.env` 文件：

```env
# 通义千问配置
DASHSCOPE_API_KEY=sk-你实际的API密钥
QWEN_MODEL=qwen-plus
```

### 5. 验证配置

运行测试命令：

```bash
python test_qwen.py
```

如果显示 "✓ API调用成功"，说明配置正确！

## 常见问题

### Q: API Key无效错误

**A**: 请检查：
1. API Key是否完整复制（以`sk-`开头）
2. 是否已开通DashScope服务
3. 账号是否有余额（新用户有免费额度）
4. API Key是否正确填入`.env`文件

### Q: 如何查看免费额度

**A**: 在DashScope控制台可以查看：
- 免费额度使用情况
- 调用次数统计
- 账户余额

### Q: 推荐使用哪个模型？

**A**:
- **qwen-plus**：推荐使用，性能好，性价比高
- **qwen-turbo**：速度快，成本低
- **qwen-max**：最强性能，成本较高

## 相关链接

- DashScope官网：https://dashscope.aliyun.com/
- API文档：https://help.aliyun.com/zh/dashscope/
- Python SDK：https://pypi.org/project/dashscope/

---

如有问题，请查看官方文档或联系阿里云技术支持。
