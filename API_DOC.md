# HTML to PNG API 说明文档

## 接口信息

- **接口地址**: `POST /convert`
- **Content-Type**: `application/json`

---

## 请求参数

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| html | string | ✅ 是 | - | HTML 内容字符串 |
| selector | string | 否 | `.container` | 要截图的 CSS 选择器 |
| full_page | boolean | 否 | false | 找不到选择器时是否截取全页 |
| width | integer | 否 | 1280 | 浏览器视口宽度（像素） |
| wait_time | integer | 否 | 1000 | 等待渲染时间（毫秒） |

### 请求示例

```json
{
  "html": "<html><head><style>.container{padding:20px;background:#f5f5f5;}</style></head><body><div class=\"container\"><h1>Hello World</h1><p>这是一段测试内容</p></div></body></html>",
  "selector": ".container",
  "width": 1280,
  "wait_time": 1000
}
```

### 最简请求（只传必需参数）

```json
{
  "html": "<html><body><h1>Hello</h1></body></html>"
}
```

---

## 返回结果

### 成功响应

```json
{
  "success": true,
  "image_url": "https://你的服务地址/images/20240218_abc12345.png",
  "error": null
}
```

### 失败响应

```json
{
  "success": false,
  "image_url": null,
  "error": "错误信息描述"
}
```

### 返回字段说明

| 字段名 | 类型 | 说明 |
|--------|------|------|
| success | boolean | 是否转换成功 |
| image_url | string | 图片访问 URL（成功时有值） |
| error | string | 错误信息（失败时有值） |

---

## 在 Coze 工作流中配置

### HTTP 请求节点配置

| 配置项 | 值 |
|--------|-----|
| 请求方法 | POST |
| URL | `https://你的服务地址/convert` |
| Headers | `Content-Type: application/json` |
| Body | 见上方请求示例 |

### 使用返回的图片

1. 接口返回 `image_url` 字段
2. 将该 URL 传递给 Coze 的「发图片」或「图片消息」节点
3. Coze 会自动加载并显示图片

---

## 调用示例

### cURL

```bash
curl -X POST "https://你的服务地址/convert" \
  -H "Content-Type: application/json" \
  -d '{
    "html": "<html><body><div class=\"container\" style=\"padding:20px;background:#eee;\"><h1>测试标题</h1></div></body></html>",
    "selector": ".container"
  }'
```

### Python

```python
import requests

# 调用接口
response = requests.post(
    "https://你的服务地址/convert",
    json={
        "html": "<html><body><h1>Hello</h1></body></html>",
        "selector": ".container"
    }
)

result = response.json()

if result["success"]:
    print(f"图片地址: {result['image_url']}")
else:
    print(f"错误: {result['error']}")
```

---

## 部署配置

### 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| PORT | 8080 | 服务监听端口 |
| HOST | localhost:8080 | 用于生成图片 URL 的主机地址 |

**重要**: 部署到 ClawCloud Run 后，需要设置 `HOST` 环境变量为你的实际域名，例如：
```
HOST=your-app.clawcloudrun.com
```

---

## 常见问题

### Q: 返回的图片 URL 无法访问？
A: 检查 `HOST` 环境变量是否设置正确，确保是实际部署的域名

### Q: 截图只显示部分内容？
A: 检查 `selector` 参数是否正确指定了要截图的元素

### Q: 图片样式不正确？
A: 确保 HTML 中包含了完整的 CSS 样式（内联或 `<style>` 标签）

### Q: 中文显示乱码？
A: 在 HTML 中添加 `<meta charset="UTF-8">`

### Q: 图片加载不完整？
A: 增加 `wait_time` 参数的值，给图片更多加载时间

### Q: 容器重启后图片丢失？
A: 本地存储方案，容器重启后图片会丢失。如需永久存储，建议改用对象存储（OSS/S3）
