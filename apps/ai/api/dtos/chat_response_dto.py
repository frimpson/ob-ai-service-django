from typing import List, Dict, Any, Optional
import time
from datetime import datetime, timezone
from apps.ai.api.dtos.base_dto import BaseDto


class ChatMessageDto(BaseDto):
    def __init__(self, role: str, content: str, id: Optional[str] = None, timestamp: Optional[int] = None):
        self.role = role or "user"
        self.content = content or ""
        now_ms = int(time.time() * 1000)
        self.id = id if id is not None else str(now_ms)
        self.timestamp = self._normalize_timestamp_to_ms(timestamp)

    @staticmethod
    def _normalize_timestamp_to_ms(ts: Optional[Any]) -> int:
        """Normalize various timestamp formats to epoch milliseconds.

        Accepts:
        - None: returns current time in ms
        - int/float: returns int(ms)
        - numeric string: coerces to int
        - ISO-8601 string (with or without fractional seconds, with 'Z' or offset): parses to ms
        Fallback: returns current time in ms on parse failure.
        """
        now_ms = int(time.time() * 1000)
        if ts is None:
            return now_ms
        if isinstance(ts, (int, float)):
            return int(ts)
        if isinstance(ts, str):
            s = ts.strip()
            # Try numeric string first (handles both integer and float strings)
            try:
                return int(float(s))
            except Exception:
                pass
            # Try ISO-8601 parsing
            try:
                if s.endswith("Z"):
                    # Try with microseconds, then without
                    try:
                        dt = datetime.strptime(s, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)
                    except ValueError:
                        dt = datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                else:
                    # fromisoformat supports offsets like +00:00
                    dt = datetime.fromisoformat(s)
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                return int(dt.timestamp() * 1000)
            except Exception:
                return now_ms
        # Fallback: best-effort int coercion
        try:
            return int(ts)  # type: ignore[arg-type]
        except Exception:
            return now_ms

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "ChatMessageDto":
        return ChatMessageDto(
            role=data.get("role", "user"),
            content=data.get("content", ""),
            id=data.get("id"),
            timestamp=data.get("timestamp"),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {"role": self.role, "content": self.content, "id": self.id, "timestamp": self.timestamp}


class ChatResponseDto(BaseDto):
    def __init__(
        self,
        response: str,
        updated_conversation: List[ChatMessageDto],
        system_prompt: Optional[str],
        model_used: str,
        estimated_tokens: int,
        prompt_tokens: Optional[int] = None,
        max_output_tokens: Optional[int] = None,
    ):
        self.response = response or ""
        self.updated_conversation = updated_conversation or []
        self.system_prompt = system_prompt
        self.model_used = model_used
        # New unified token contract
        self.prompt_tokens = int(prompt_tokens) if prompt_tokens is not None else 0
        self.max_output_tokens = int(max_output_tokens) if max_output_tokens is not None else 0
        # estimated_tokens is now the total (prompt + output) for backward compatibility
        self.estimated_tokens = int(estimated_tokens)

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "ChatResponseDto":
        raw_conv = data.get("updated_conversation", [])
        conv: List[ChatMessageDto] = []
        for item in raw_conv:
            if isinstance(item, ChatMessageDto):
                conv.append(item)
            elif isinstance(item, dict):
                conv.append(ChatMessageDto.from_dict(item))
        return ChatResponseDto(
            response=data.get("response", ""),
            updated_conversation=conv,
            system_prompt=data.get("system_prompt"),
            model_used=data.get("model_used", ""),
            estimated_tokens=int(data.get("estimated_tokens", 0)),
            prompt_tokens=data.get("prompt_tokens"),
            max_output_tokens=data.get("max_output_tokens"),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "response": self.response,
            "updated_conversation": [m.to_dict() for m in self.updated_conversation],
            "system_prompt": self.system_prompt,
            "model_used": self.model_used,
            "estimated_tokens": self.estimated_tokens,
            "prompt_tokens": self.prompt_tokens,
            "max_output_tokens": self.max_output_tokens,
        }


