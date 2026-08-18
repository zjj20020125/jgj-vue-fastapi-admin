"""
AGV大屏反向代理
通过后端代理访问HTTPS证书不匹配的AGV大屏，绕过浏览器证书校验
"""
from fastapi import APIRouter, Request, Response, HTTPException
import httpx

router = APIRouter(prefix="/agv-proxy", tags=["AGV大屏代理"])

TARGET_BASE = "https://172.16.10.73:11901"
# 代理基础路径（前端访问的相对前缀）
PROXY_PREFIX = "/api/v1/agv-proxy"

def get_client():
    # verify=False 跳过证书校验
    return httpx.Client(verify=False, timeout=30.0, follow_redirects=True)


def rewrite_content(content: bytes, content_type: str, path: str) -> bytes:
    """重写响应内容中的URL，把绝对URL转为代理相对URL"""
    if not content:
        return content

    # 仅处理文本类内容（HTML/JS/CSS）
    ct = (content_type or "").lower()
    if not any(t in ct for t in ["text/html", "javascript", "text/css", "application/json"]):
        return content

    try:
        text = content.decode("utf-8", errors="ignore")
    except Exception:
        return content

    # 将绝对URL替换为代理路径
    # https://172.16.10.73:11901/xxx -> /api/v1/agv-proxy/xxx
    text = text.replace("https://172.16.10.73:11901/", f"{PROXY_PREFIX}/")
    text = text.replace("https://172.16.10.73:11901", PROXY_PREFIX)
    # http 变体也处理
    text = text.replace("http://172.16.10.73:11901/", f"{PROXY_PREFIX}/")
    text = text.replace("http://172.16.10.73:11901", PROXY_PREFIX)

    return text.encode("utf-8")


@router.get("/{path:path}")
async def proxy_agv(path: str, request: Request):
    """代理AGV大屏的所有请求"""
    target_url = f"{TARGET_BASE}/{path}"

    # 复制请求头，去掉host相关
    headers = dict(request.headers)
    headers.pop("host", None)
    headers.pop("content-length", None)
    headers.pop("authorization", None)
    # 让目标服务器认为是直接访问
    headers["Referer"] = TARGET_BASE + "/"
    headers["Origin"] = TARGET_BASE

    # 获取查询参数
    params = dict(request.query_params)

    try:
        client = get_client()
        body = await request.body()

        resp = client.request(
            method=request.method,
            url=target_url,
            headers=headers,
            params=params,
            content=body if body else None,
        )

        # 过滤响应头
        excluded = {"content-encoding", "transfer-encoding", "content-length", "connection"}
        resp_headers = {
            k: v for k, v in resp.headers.items()
            if k.lower() not in excluded
        }

        content_type = resp.headers.get("content-type", "")
        content = resp.content
        # 重写内容中的绝对URL
        content = rewrite_content(content, content_type, path)

        client.close()

        return Response(
            content=content,
            status_code=resp.status_code,
            headers=resp_headers,
            media_type=content_type,
        )
    except httpx.ConnectError as e:
        raise HTTPException(status_code=502, detail=f"无法连接到AGV服务器: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"代理错误: {str(e)}")
