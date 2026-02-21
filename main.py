import asyncio
import os
import tempfile
import uuid
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from playwright.async_api import async_playwright

app = FastAPI(title="HTML to PNG API", description="将 HTML 内容转换为 PNG 图片")

# 创建图片存储目录
# 本地运行用 ./images，Docker 容器内用 /app/images
IMAGES_DIR = os.getenv("IMAGES_DIR", "./images")
os.makedirs(IMAGES_DIR, exist_ok=True)

# 挂载静态文件目录
app.mount("/images", StaticFiles(directory=IMAGES_DIR), name="images")


class HtmlRequest(BaseModel):
    html: str
    selector: str = ".container"  # 要截图的元素选择器
    full_page: bool = False  # 找不到选择器时是否截取全页
    width: int = 1280  # 视口宽度
    wait_time: int = 1000  # 等待渲染时间（毫秒）


class ConvertResponse(BaseModel):
    success: bool
    image_url: str = None  # 图片访问 URL
    error: str = None


@app.get("/")
async def root():
    return {"message": "HTML to PNG API is running", "docs": "/docs"}


@app.post("/convert", response_model=ConvertResponse)
async def convert_html_to_png(request: HtmlRequest):
    """
    将 HTML 内容转换为 PNG 图片

    入参：
    - html: HTML 内容字符串
    - selector: 要截图的 CSS 选择器（默认 .container）
    - full_page: 找不到选择器时是否截取全页
    - width: 浏览器视口宽度
    - wait_time: 等待渲染时间（毫秒）

    出参：
    - success: 是否成功
    - image_url: 图片访问 URL
    - error: 错误信息（如果有）
    """
    temp_html = None
    image_filename = None

    try:
        # 创建临时 HTML 文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            f.write(request.html)
            temp_html = f.name

        # 生成唯一文件名
        image_filename = f"{datetime.now().strftime('%Y%m%d')}_{uuid.uuid4().hex[:8]}.png"
        image_path = os.path.join(IMAGES_DIR, image_filename)

        # 执行转换
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            await page.set_viewport_size({"width": request.width, "height": 800})

            await page.goto(f"file://{temp_html}")
            await page.wait_for_load_state("networkidle")
            await asyncio.sleep(request.wait_time / 1000)

            # 尝试查找指定选择器
            element = await page.query_selector(request.selector)
            if element:
                await element.screenshot(path=image_path)
            elif request.full_page:
                await page.screenshot(path=image_path, full_page=True)
            else:
                await page.screenshot(path=image_path)

            await browser.close()

        # 获取请求的 base URL（用于构建完整图片 URL）
        # 注意：实际部署时需要替换为你的真实域名
        host = os.getenv("HOST", "localhost:8080")
        image_url = f"http://{host}/images/{image_filename}"

        return ConvertResponse(
            success=True,
            image_url=image_url
        )

    except Exception as e:
        # 如果出错，删除已生成的图片
        if image_filename:
            image_path = os.path.join(IMAGES_DIR, image_filename)
            if os.path.exists(image_path):
                os.unlink(image_path)

        return ConvertResponse(
            success=False,
            error=str(e)
        )

    finally:
        # 清理临时 HTML 文件
        if temp_html and os.path.exists(temp_html):
            os.unlink(temp_html)


@app.on_event("startup")
async def startup():
    """启动时安装 Playwright 浏览器"""
    os.system("playwright install chromium")
    os.system("playwright install-deps chromium")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8080)))
