import asyncio
from playwright.async_api import async_playwright
import os


async def capture_html_to_image(html_file_path, output_image_path):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()

        # 获取文件的绝对路径
        abs_path = os.path.abspath(html_file_path)
        url = f"file://{abs_path}"

        await page.goto(url)

        # 等待内容加载
        await page.wait_for_load_state("networkidle")

        # 获取容器元素
        container = await page.query_selector(".container")
        if container:
            # 如果有容器，只截取容器部分
            await container.screenshot(path=output_image_path)
        else:
            # 否则截取全屏
            await page.screenshot(path=output_image_path, full_page=True)

        await browser.close()


if __name__ == "__main__":
    html_input = "/home/ubuntu/upload/pasted_content.txt"
    # 将输入文件重命名为 .html 以便浏览器正确解析
    html_temp = "/home/ubuntu/temp_content.html"
    os.system(f"cp {html_input} {html_temp}")

    output_img = "/home/ubuntu/output_image.png"
    asyncio.run(capture_html_to_image(html_temp, output_img))
    print(f"Image saved to {output_img}")