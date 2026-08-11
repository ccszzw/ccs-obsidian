import httpx

from app.config import settings


async def wx_code_to_session(code: str) -> dict:
    """调用微信 code2session 接口,换取 openid。

    未配置 WX_APPID/WX_SECRET 时进入开发模式,以 code 派生伪 openid,
    便于本地联调时无需真实微信凭据即可走通登录流程。
    """
    if not settings.WX_APPID or not settings.WX_SECRET:
        return {"openid": f"dev_{code[:40]}"}
    url = "https://api.weixin.qq.com/sns/jscode2session"
    params = {
        "appid": settings.WX_APPID,
        "secret": settings.WX_SECRET,
        "js_code": code,
        "grant_type": "authorization_code",
    }
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()
    if "openid" not in data:
        raise ValueError(f"微信登录失败: {data.get('errmsg', data)}")
    return data
