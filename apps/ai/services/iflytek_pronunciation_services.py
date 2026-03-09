import base64
import hashlib
import hmac
import json
import os
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import formatdate

import websocket

from apps.ai.api.dtos.transcribe_audio_dto import TranscribeAudioDto
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils

WS_URL = "ws://ise-api-sg.xf-yun.com/v2/ise"
CHUNK_SIZE = 1280
CHUNK_INTERVAL_MS = 0.04  # 40ms

CHINESE_LANG_CODES = {'zh', 'zh_cn', 'yue', 'cm'}


class IFlytekPronunciationServices:

    def __init__(self):
        self.app_id = os.getenv('IFLYTEK_APP_ID')
        self.api_key = os.getenv('IFLYTEK_API_KEY')
        self.api_secret = os.getenv('IFLYTEK_API_SECRET')
        if not all([self.app_id, self.api_key, self.api_secret]):
            raise ValueError("IFLYTEK_APP_ID, IFLYTEK_API_KEY, and IFLYTEK_API_SECRET must all be set.")

    def transcribe_audio(self, dto: TranscribeAudioDto) -> dict:
        try:
            audio = self._get_audio(dto)
            url = self._build_ws_url()
            ent = self._get_ent(dto.language)
            reference_text = dto.prompt or ""
            raw_b64 = self._send_via_websocket(url, audio, ent, reference_text)
            return self._parse_result(raw_b64)
        except Exception as e:
            DebugUtils.logger.warning(f"iFLYTEK pronunciation assessment failed: {e}")
            ExceptionUtils.log_exception(e)
            raise

    # --- Private ---

    def _get_audio(self, dto: TranscribeAudioDto) -> bytes:
        if dto.file_content:
            return dto.file_content
        if dto.file_path:
            with open(dto.file_path, "rb") as f:
                return f.read()
        raise ValueError("Either file_path or file_content must be provided.")

    def _get_ent(self, language: str) -> str:
        if language and language.lower() in CHINESE_LANG_CODES:
            return "cn_vip"
        return "en_vip"

    def _build_ws_url(self) -> str:
        from urllib.parse import urlencode
        host = "ise-api-sg.xf-yun.com"
        path = "/v2/ise"
        date = formatdate(timeval=None, localtime=False, usegmt=True)

        signature_origin = f"host: {host}\ndate: {date}\nGET {path} HTTP/1.1"
        signature_sha = hmac.new(
            self.api_secret.encode("utf-8"),
            signature_origin.encode("utf-8"),
            digestmod=hashlib.sha256
        ).digest()
        signature = base64.b64encode(signature_sha).decode("utf-8")

        authorization_origin = (
            f'api_key="{self.api_key}", algorithm="hmac-sha256", '
            f'headers="host date request-line", signature="{signature}"'
        )
        authorization = base64.b64encode(authorization_origin.encode("utf-8")).decode("utf-8")

        params = urlencode({
            "authorization": authorization,
            "date": date,
            "host": host,
        })
        return f"{WS_URL}?{params}"

    def _send_via_websocket(self, url: str, audio: bytes, ent: str, reference_text: str) -> str:
        result_frames = []

        def on_message(ws, message):
            data = json.loads(message)
            code = data.get("code", -1)
            if code != 0:
                DebugUtils.logger.warning(f"iFLYTEK WS error code {code}: {data.get('message')}")
                ws.close()
                return
            frame_data = data.get("data", {}).get("data", "")
            if frame_data:
                result_frames.append(frame_data)
            if data.get("data", {}).get("status") == 2:
                ws.close()

        def on_error(ws, error):
            DebugUtils.logger.warning(f"iFLYTEK WS error: {error}")

        def on_open(ws):
            # Phase 1: send ssb (parameter frame)
            ssb_frame = {
                "common": {"app_id": self.app_id},
                "business": {
                    "aue": "raw",
                    "auf": "audio/L16;rate=16000",
                    "category": "read_sentence",
                    "cmd": "ssb",
                    "ent": ent,
                    "sub": "ise",
                    "text": "\uFEFF" + reference_text,
                    "ttp_skip": True,
                    "rst": "entirety",
                    "ise_unite": "1",
                    "extra_ability": "syll_phone_err_msg;pitch;multi_dimension",
                },
                "data": {"status": 0},
            }
            ws.send(json.dumps(ssb_frame))

            # Phase 2: stream audio chunks
            total = len(audio)
            offset = 0
            first = True
            while offset < total:
                chunk = audio[offset: offset + CHUNK_SIZE]
                offset += CHUNK_SIZE
                is_last = offset >= total

                aus = 1 if first else (4 if is_last else 2)
                status = 2 if is_last else 1
                first = False

                auw_frame = {
                    "business": {"cmd": "auw", "aus": aus},
                    "data": {
                        "status": status,
                        "data": base64.b64encode(chunk).decode("utf-8"),
                    },
                }
                ws.send(json.dumps(auw_frame))
                time.sleep(CHUNK_INTERVAL_MS)

        ws_app = websocket.WebSocketApp(
            url,
            on_message=on_message,
            on_error=on_error,
            on_open=on_open,
        )
        ws_app.run_forever()

        return "".join(result_frames)

    def _parse_result(self, b64_xml: str) -> dict:
        if not b64_xml:
            return {"text": None, "overall_score": None, "tone_score": None,
                    "fluency_score": None, "accuracy_score": None, "words": []}

        xml_bytes = base64.b64decode(b64_xml)
        root = ET.fromstring(xml_bytes.decode("utf-8"))

        result = {
            "text": None,
            "overall_score": None,
            "tone_score": None,
            "fluency_score": None,
            "accuracy_score": None,
            "words": [],
        }

        # Top-level read_sentence or read_word node carries aggregate scores
        score_node = (
            root.find(".//read_sentence")
            or root.find(".//read_word")
            or root.find(".//read_syllable")
        )
        if score_node is not None:
            result["overall_score"] = self._float(score_node.get("total_score"))
            result["tone_score"] = self._float(score_node.get("tone_score"))
            result["fluency_score"] = self._float(score_node.get("fluency_score"))
            result["accuracy_score"] = self._float(score_node.get("accuracy_score") or score_node.get("phone_score"))

        # Per-word breakdown
        words = []
        for word_node in root.iter("word"):
            word_entry = {
                "word": word_node.get("content", ""),
                "pinyin": word_node.get("symbol", ""),
                "tone_score": self._float(word_node.get("tone_score")),
                "phones": [],
            }
            for phone_node in word_node.iter("phone"):
                word_entry["phones"].append({
                    "content": phone_node.get("content", ""),
                    "tone": phone_node.get("mono_tone", ""),
                    "dp_message": phone_node.get("dp_message", "0"),
                    "error_level": phone_node.get("perr_level_msg", ""),
                })
            words.append(word_entry)

        result["words"] = words
        if words:
            result["text"] = "".join(w["word"] for w in words)

        return result

    @staticmethod
    def _float(value) -> float | None:
        try:
            return float(value) if value is not None else None
        except (ValueError, TypeError):
            return None
