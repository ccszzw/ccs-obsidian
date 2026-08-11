import json
import logging

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "你是流浪动物救助系统的重复检测 AI。请根据图片内容与文字描述,判断两条"
    "救助留言是否在描述同一只/同一群流浪动物(颜色、品种、伤痕、位置等特征)。"
    '只输出 JSON,不要输出其他内容,格式:'
    '{"same": true/false, "similarity": 0.0~1.0, "reason": "简要理由"}'
)


class AIClient:
    """OpenAI 兼容的多模态大模型客户端(通义千问 VL / GPT-4V / GLM-4V 等)。"""

    def __init__(self) -> None:
        self.api_key = settings.AI_API_KEY
        self.base_url = settings.AI_API_BASE_URL.rstrip("/")
        self.model = settings.AI_MODEL

    @property
    def enabled(self) -> bool:
        return bool(self.api_key and self.base_url and self.model)

    async def compare(
        self,
        text_a: str,
        text_b: str,
        image_urls_a: list[str],
        image_urls_b: list[str],
    ) -> tuple[float, str] | None:
        """返回 (图文综合相似度 [0,1], 理由);未配置模型时返回 None。"""
        if not self.enabled:
            logger.info("AI 模型未配置,跳过图文比对")
            return None

        content: list[dict] = [{"type": "text", "text": SYSTEM_PROMPT}]
        for url in image_urls_a[:2] + image_urls_b[:2]:
            content.append({"type": "image_url", "image_url": {"url": url}})
        content.append({
            "type": "text",
            "text": f"留言A文字:\n{text_a[:500]}\n\n留言B文字:\n{text_b[:500]}",
        })

        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": content}],
            "temperature": 0.1,
        }

        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()

        raw = data["choices"][0]["message"]["content"]
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            # 兼容模型输出包含 ```json 包裹的情况
            start = raw.find("{")
            end = raw.rfind("}")
            parsed = json.loads(raw[start : end + 1])

        similarity = float(parsed.get("similarity", 0.0))
        similarity = max(0.0, min(1.0, similarity))
        return similarity, str(parsed.get("reason", ""))


ai_client = AIClient()
