import os
import json
from abc import ABC, abstractmethod
from typing import List, Dict, Optional


class BaseAIBackend(ABC):
    @abstractmethod
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        pass


class MockAIBackend(BaseAIBackend):
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        user_message = ""
        for msg in messages:
            if msg["role"] == "user":
                user_message = msg["content"]
                break
        
        if "技能" in user_message or "JD" in user_message or "岗位" in user_message or "skill" in user_message.lower():
            return self._mock_skills(user_message)
        elif "提问" in user_message or "question" in user_message.lower():
            return self._mock_questions(user_message)
        elif "润色" in user_message or "优化" in user_message or "polish" in user_message.lower():
            return self._mock_polish(user_message)
        elif "简介" in user_message or "summary" in user_message.lower():
            return self._mock_summary(user_message)
        else:
            return "这是AI的模拟回复。在生产环境中，这里将调用真实的AI模型API。"
    
    def _mock_polish(self, text: str) -> str:
        return """通过深入分析岗位职责与业务目标，成功主导并推进了核心项目的全流程管理。
- 运用敏捷开发方法论，优化项目交付流程，将平均交付周期缩短15%，显著提升团队整体效率
- 建立跨部门协作机制，有效协调产品、设计、测试等多方资源，确保项目按期高质量交付
- 构建项目风险预警体系，主动识别并化解潜在风险，项目成功率提升至95%以上"""
    
    def _mock_summary(self, text: str) -> str:
        return """5年以上全栈开发经验，精通React、Vue等前端框架及Node.js后端技术栈。
曾主导多个千万级用户产品的架构设计与技术选型，具备从0到1搭建大型项目的丰富经验。
善于技术攻关与团队管理，带领团队完成多次重要技术升级，系统性能提升40%以上。
对前沿技术保持高度热情，持续关注行业动态，致力于用技术创造业务价值。"""
    
    def _mock_skills(self, text: str) -> str:
        return json.dumps({
            "matched_keywords": ["React", "JavaScript", "TypeScript", "CSS", "HTML", "Git"],
            "missing_keywords": ["Node.js", "Webpack", "Jest", "CI/CD", "微前端", "性能优化"],
            "suggestions": [
                "建议在技能部分添加 Node.js 和 Webpack",
                "可以在工作经历中体现 CI/CD 相关经验",
                "补充性能优化方面的具体案例会更有竞争力",
                "微前端是当前热门方向，如有相关经验建议突出展示"
            ]
        }, ensure_ascii=False)
    
    def _mock_questions(self, text: str) -> str:
        return json.dumps([
            "您在这个项目中具体负责哪些核心模块的开发？",
            "项目的主要目标和挑战是什么？您是如何应对的？",
            "您在项目中有没有做出过什么关键的技术决策？",
            "项目最终取得了哪些可量化的成果？（如性能提升百分比、用户增长等）",
            "您在团队中扮演什么角色？有没有带领过其他成员？"
        ], ensure_ascii=False)


class OpenAIBackend(BaseAIBackend):
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.model = model
        self.base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        try:
            import urllib.request
            import urllib.error
            
            if not self.api_key:
                raise ValueError("OpenAI API key not configured")
            
            payload = json.dumps({
                "model": self.model,
                "messages": messages,
                "temperature": kwargs.get("temperature", 0.7),
                "max_tokens": kwargs.get("max_tokens", 2000),
            }).encode("utf-8")
            
            req = urllib.request.Request(
                f"{self.base_url}/chat/completions",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}",
                },
                method="POST",
            )
            
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode("utf-8"))
                return result["choices"][0]["message"]["content"]
        except ImportError:
            raise
        except Exception as e:
            raise RuntimeError(f"OpenAI API call failed: {str(e)}")


class ClaudeBackend(BaseAIBackend):
    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-sonnet-20240229"):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self.model = model
        self.base_url = os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com/v1")
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        try:
            import urllib.request
            import urllib.error
            
            if not self.api_key:
                raise ValueError("Anthropic API key not configured")
            
            system = ""
            user_messages = []
            for msg in messages:
                if msg["role"] == "system":
                    system = msg["content"]
                else:
                    user_messages.append(msg)
            
            payload = json.dumps({
                "model": self.model,
                "max_tokens": kwargs.get("max_tokens", 2000),
                "system": system,
                "messages": user_messages,
                "temperature": kwargs.get("temperature", 0.7),
            }).encode("utf-8")
            
            req = urllib.request.Request(
                f"{self.base_url}/messages",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                },
                method="POST",
            )
            
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode("utf-8"))
                return result["content"][0]["text"]
        except ImportError:
            raise
        except Exception as e:
            raise RuntimeError(f"Claude API call failed: {str(e)}")


class AIService:
    def __init__(self, backend: Optional[BaseAIBackend] = None):
        self.backend = backend or MockAIBackend()
    
    def set_backend(self, backend: BaseAIBackend):
        self.backend = backend
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        return self.backend.chat(messages, **kwargs)


_default_service = None

def get_ai_service() -> AIService:
    global _default_service
    if _default_service is None:
        backend_type = os.environ.get("AI_BACKEND", "mock").lower()
        if backend_type == "openai":
            backend = OpenAIBackend()
        elif backend_type == "claude":
            backend = ClaudeBackend()
        else:
            backend = MockAIBackend()
        _default_service = AIService(backend)
    return _default_service
