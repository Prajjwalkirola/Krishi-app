#!/usr/bin/env python3
"""
AI GSM Call Gateway System (USB Android -> PC -> AI -> Caller)

Flow:
1. Detect call state via ADB logcat.
2. Auto-answer when RINGING.
3. Listen to farmer speech via PC microphone.
4. Send query to backend AI endpoint.
5. Convert response to Hindi speech.
6. Push and play response audio on Android during active call.
7. Repeat until caller ends or max turns reached.
"""

from __future__ import annotations

import argparse
import array
import dataclasses
import hashlib
import json
import logging
import math
import os
import queue
import random
import re
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse, urlunparse

import requests
from gtts import gTTS

try:
    import speech_recognition as sr
except Exception:
    sr = None

try:
    from TTS.api import TTS as CoquiTTS
except Exception:
    CoquiTTS = None

try:
    from dotenv import load_dotenv
except Exception:
    load_dotenv = None


if load_dotenv is not None:
    # Prefer a dedicated gateway env file, then fall back to generic .env.
    load_dotenv(dotenv_path=".env.gsm-gateway", override=False)
    load_dotenv(override=False)


def _env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if not value:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if not value:
        return default
    try:
        return float(value)
    except ValueError:
        return default


def _env_optional_int(name: str) -> Optional[int]:
    value = os.getenv(name, "").strip()
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        return None


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    return default


LANGUAGE_ALIAS_MAP = {
    "hindi": "hi",
    "hinglish": "hi",
    "english": "en",
    "bengali": "bn",
    "bangla": "bn",
    "marathi": "mr",
    "gujarati": "gu",
    "punjabi": "pa",
    "tamil": "ta",
    "telugu": "te",
    "kannada": "kn",
    "malayalam": "ml",
}

LANGUAGE_TO_LOCALE = {
    "hi": "hi-IN",
    "en": "en-IN",
    "bn": "bn-IN",
    "mr": "mr-IN",
    "gu": "gu-IN",
    "pa": "pa-IN",
    "ta": "ta-IN",
    "te": "te-IN",
    "kn": "kn-IN",
    "ml": "ml-IN",
}

TRANSLITERATED_LANGUAGE_HINTS = {
    "hi": {
        "kisan",
        "fasal",
        "mausam",
        "mitti",
        "sinchai",
        "beej",
        "kheti",
        "krishi",
        "mandi",
        "bhav",
    },
    "pa": {
        "sat",
        "sri",
        "akal",
        "tusi",
        "punjab",
        "kinna",
        "chahida",
        "paani",
        "kheti",
        "veer",
    },
    "gu": {
        "kem",
        "cho",
        "khedut",
        "havaaman",
        "mara",
        "chhe",
        "nathi",
        "pak",
        "bhav",
    },
    "bn": {
        "amar",
        "tomar",
        "foshol",
        "abohawa",
        "bajar",
        "dhaner",
        "kibhabe",
    },
    "mr": {
        "majha",
        "sheti",
        "havaman",
        "pik",
        "bajar",
        "kay",
        "kasa",
        "ahe",
    },
}

ENGLISH_DETECTION_HINTS = {
    "hello",
    "weather",
    "market",
    "price",
    "disease",
    "yield",
    "soil",
    "crop",
    "advice",
    "please",
    "help",
    "today",
    "tomorrow",
}


def _normalize_language_code(value: str, default: str = "hi") -> str:
    token = (value or "").strip().lower()
    if not token:
        return default
    token = token.replace("_", "-")
    if "-" in token:
        token = token.split("-", 1)[0]
    token = LANGUAGE_ALIAS_MAP.get(token, token)
    if token in LANGUAGE_TO_LOCALE:
        return token
    return default


@dataclasses.dataclass
class GatewayConfig:
    adb_path: str = os.getenv("ADB_PATH", "adb")
    adb_serial: str = os.getenv("ADB_SERIAL", "").strip()
    allow_emulator_device: bool = _env_bool("ALLOW_EMULATOR_DEVICE", False)
    backend_query_url: str = os.getenv(
        "BACKEND_QUERY_URL", "http://localhost:8000/farmer-query"
    )
    backend_timeout_sec: float = _env_float("BACKEND_TIMEOUT_SEC", 12.0)
    backend_timeout_fallback_text: str = os.getenv(
        "BACKEND_TIMEOUT_FALLBACK_TEXT",
        "System thoda vyast hai. Kripya apna sawal ek baar phir chhote roop me batayen.",
    )
    backend_language: str = os.getenv("BACKEND_LANGUAGE", "hi")

    stt_engine: str = os.getenv("STT_ENGINE", "google").strip().lower()
    stt_language: str = os.getenv("STT_LANGUAGE", "hi-IN")
    stt_language_candidates: str = os.getenv(
        "STT_LANGUAGE_CANDIDATES",
        "hi-IN,en-IN,bn-IN,mr-IN,gu-IN,pa-IN,ta-IN,te-IN,kn-IN,ml-IN",
    ).strip()
    auto_detect_caller_language: bool = _env_bool("AUTO_DETECT_CALLER_LANGUAGE", True)
    lock_language_per_call: bool = _env_bool("LOCK_LANGUAGE_PER_CALL", True)
    auto_detect_voice_profile: bool = _env_bool("AUTO_DETECT_VOICE_PROFILE", True)
    whisper_model: str = os.getenv("WHISPER_MODEL", "small")
    mic_device_index: Optional[int] = _env_optional_int("MIC_DEVICE_INDEX")
    listen_timeout_sec: float = _env_float("LISTEN_TIMEOUT_SEC", 7.0)
    phrase_time_limit_sec: float = _env_float("PHRASE_TIME_LIMIT_SEC", 9.0)
    ambient_adjust_sec: float = _env_float("AMBIENT_ADJUST_SEC", 0.35)
    enable_dtmf_detection: bool = _env_bool("ENABLE_DTMF_DETECTION", True)
    dtmf_min_rms: float = _env_float("DTMF_MIN_RMS", 700.0)
    dtmf_power_ratio: float = _env_float("DTMF_POWER_RATIO", 3.2)
    dtmf_min_votes: int = _env_int("DTMF_MIN_VOTES", 2)
    dtmf_allow_abcd: bool = _env_bool("DTMF_ALLOW_ABCD", False)

    tts_engine: str = os.getenv("TTS_ENGINE", "gtts").strip().lower()
    tts_language: str = os.getenv("TTS_LANGUAGE", "hi")
    voice_profile: str = os.getenv("VOICE_PROFILE", "female").strip().lower()
    female_voice_dataset_dir: str = os.getenv(
        "FEMALE_VOICE_DATASET_DIR", r"D:\dataset\New folder\data\female"
    ).strip()
    male_voice_dataset_dir: str = os.getenv(
        "MALE_VOICE_DATASET_DIR", r"D:\dataset\New folder\data\male"
    ).strip()
    coqui_model_name: str = os.getenv(
        "COQUI_MODEL_NAME", "tts_models/multilingual/multi-dataset/xtts_v2"
    ).strip()
    coqui_language: str = os.getenv("COQUI_LANGUAGE", "hi").strip()
    coqui_use_gpu: bool = _env_bool("COQUI_USE_GPU", False)
    voice_output_mode: str = os.getenv("VOICE_OUTPUT_MODE", "android_tts_broadcast").strip().lower()
    phone_tts_broadcast_action: str = os.getenv(
        "PHONE_TTS_BROADCAST_ACTION", "com.krishi.voice.SPEAK"
    ).strip()
    phone_tts_bridge_package: str = os.getenv(
        "PHONE_TTS_BRIDGE_PACKAGE", "com.example.krishi_app"
    ).strip()
    phone_tts_bridge_component: str = os.getenv(
        "PHONE_TTS_BRIDGE_COMPONENT", "com.example.krishi_app/.voice.PhoneTtsReceiver"
    ).strip()
    phone_tts_auth_token: str = os.getenv(
        "PHONE_TTS_AUTH_TOKEN", "krishi_voice_token_2026"
    ).strip()
    phone_tts_language: str = os.getenv("PHONE_TTS_LANGUAGE", "hi-IN").strip()
    phone_tts_stream: str = os.getenv("PHONE_TTS_STREAM", "voice_call").strip().lower()
    phone_tts_force_speaker: bool = _env_bool("PHONE_TTS_FORCE_SPEAKER", False)
    phone_tts_audio_mode: str = os.getenv("PHONE_TTS_AUDIO_MODE", "in_communication").strip().lower()
    phone_tts_rate: float = _env_float("PHONE_TTS_RATE", 0.95)
    phone_tts_pitch: float = _env_float("PHONE_TTS_PITCH", 1.0)
    in_call_tts_route_earpiece: bool = _env_bool("IN_CALL_TTS_ROUTE_EARPIECE", True)
    realtime_voice_stream: bool = _env_bool("REALTIME_VOICE_STREAM", True)
    realtime_max_chunk_chars: int = _env_int("REALTIME_MAX_CHUNK_CHARS", 70)
    realtime_inter_chunk_gap_sec: float = _env_float("REALTIME_INTER_CHUNK_GAP_SEC", 0.15)
    broadcast_min_wait_sec: float = _env_float("BROADCAST_MIN_WAIT_SEC", 0.7)
    broadcast_max_wait_sec: float = _env_float("BROADCAST_MAX_WAIT_SEC", 8.0)
    temp_audio_dir: str = os.getenv("TEMP_AUDIO_DIR", ".gateway_audio")
    remote_audio_dir: str = os.getenv("REMOTE_AUDIO_DIR", "/sdcard/Download/krishi_gateway")
    phone_play_command_template: str = os.getenv(
        "PHONE_PLAY_COMMAND_TEMPLATE",
        "am start -a android.intent.action.VIEW -d file://{remote_path} -t {mime_type}",
    )
    phone_player_package: str = os.getenv("PHONE_PLAYER_PACKAGE", "").strip()
    playback_padding_sec: float = _env_float("PLAYBACK_PADDING_SEC", 1.0)
    tts_play_retries: int = _env_int("TTS_PLAY_RETRIES", 2)
    prewarm_prompt_audio: bool = _env_bool("PREWARM_PROMPT_AUDIO", True)
    media_volume_level: int = _env_int("MEDIA_VOLUME_LEVEL", 22)
    voice_call_volume_level: int = _env_int("VOICE_CALL_VOLUME_LEVEL", 5)
    force_speakerphone: bool = _env_bool("FORCE_SPEAKERPHONE", True)
    speaker_toggle_tap_x: Optional[int] = _env_optional_int("SPEAKER_TAP_X")
    speaker_toggle_tap_y: Optional[int] = _env_optional_int("SPEAKER_TAP_Y")
    call_state_poll_sec: float = _env_float("CALL_STATE_POLL_SEC", 1.0)
    device_health_check_sec: float = _env_float("DEVICE_HEALTH_CHECK_SEC", 5.0)
    call_volume_keypress_count: int = _env_int("CALL_VOLUME_KEYPRESS_COUNT", 8)
    force_media_play_keyevent: bool = _env_bool("FORCE_MEDIA_PLAY_KEYEVENT", True)

    answer_delay_sec: float = _env_float("ANSWER_DELAY_SEC", 1.5)
    offhook_wait_sec: float = _env_float("OFFHOOK_WAIT_SEC", 8.0)
    reconnect_sleep_sec: float = _env_float("RECONNECT_SLEEP_SEC", 4.0)
    reconnect_max_sleep_sec: float = _env_float("RECONNECT_MAX_SLEEP_SEC", 20.0)
    max_turns: int = _env_int("MAX_TURNS", 0)
    max_no_input_retries: int = _env_int("MAX_NO_INPUT_RETRIES", 2)
    auto_end_call_on_no_input: bool = _env_bool("AUTO_END_CALL_ON_NO_INPUT", False)
    auto_end_call_on_session_complete: bool = _env_bool("AUTO_END_CALL_ON_SESSION_COMPLETE", False)
    call_session_idle_wait_sec: float = _env_float("CALL_SESSION_IDLE_WAIT_SEC", 360.0)
    call_flow_mode: str = os.getenv("CALL_FLOW_MODE", "guided").strip().lower()
    ask_continue_prompt_each_turn: bool = _env_bool("ASK_CONTINUE_PROMPT_EACH_TURN", False)
    persist_conversation_logs: bool = _env_bool("PERSIST_CONVERSATION_LOGS", True)
    conversation_log_dir: str = os.getenv("CONVERSATION_LOG_DIR", "call_logs").strip()

    greeting_text: str = os.getenv(
        "GREETING_TEXT",
        "à¤¨à¤®à¤¸à¥à¤¤à¥‡ à¤•à¤¿à¤¸à¤¾à¤¨ à¤­à¤¾à¤ˆà¥¤ à¤•à¥ƒà¤ªà¤¯à¤¾ à¤…à¤ªà¤¨à¤¾ à¤¸à¤µà¤¾à¤² à¤¸à¤¾à¤« à¤†à¤µà¤¾à¤œà¤¼ à¤®à¥‡à¤‚ à¤¬à¤¤à¤¾à¤‡à¤à¥¤",
    )
    guided_menu_prompt_text: str = os.getenv(
        "GUIDED_MENU_PROMPT_TEXT",
        (
            "Kripya option chunen. Press ya bolo: 1 mausam, 2 mandi bhav, 3 fasal salaah, "
            "4 rog-keet madad, 5 mitti, 6 paidavar estimate, 7 kaam-schedule. "
            "Agar free baat karni hai to 8 bolo."
        ),
    )
    guided_menu_invalid_text: str = os.getenv(
        "GUIDED_MENU_INVALID_TEXT",
        "Option samajh nahi aaya. Kripya 1 se 8 tak option bolen ya direct apna sawal batayen.",
    )
    guided_menu_auto_ack_text: str = os.getenv(
        "GUIDED_MENU_AUTO_ACK_TEXT",
        "Theek hai. Ab aap seedha apna sawal bol sakte hain.",
    )
    guided_menu_selected_text: str = os.getenv(
        "GUIDED_MENU_SELECTED_TEXT",
        "Theek hai. Is vishay par apna sawal bataiye.",
    )
    repeat_prompt_text: str = os.getenv(
        "REPEAT_PROMPT_TEXT",
        "à¤†à¤µà¤¾à¤œà¤¼ à¤¸à¤¾à¤« à¤¨à¤¹à¥€à¤‚ à¤†à¤ˆà¥¤ à¤•à¥ƒà¤ªà¤¯à¤¾ à¤«à¤¿à¤° à¤¸à¥‡ à¤¬à¤¤à¤¾à¤‡à¤à¥¤",
    )
    continue_prompt_text: str = os.getenv(
        "CONTINUE_PROMPT_TEXT",
        "à¤•à¥à¤¯à¤¾ à¤†à¤ªà¤•à¥‹ à¤”à¤° à¤•à¥à¤› à¤ªà¥‚à¤›à¤¨à¤¾ à¤¹à¥ˆ? à¤¹à¤¾à¤ à¤¯à¤¾ à¤¨à¤¹à¥€à¤‚ à¤•à¤¹à¤¿à¤à¥¤",
    )
    no_input_hangup_text: str = os.getenv(
        "NO_INPUT_HANGUP_TEXT",
        "à¤•à¥‹à¤ˆ à¤†à¤µà¤¾à¤œà¤¼ à¤¨à¤¹à¥€à¤‚ à¤®à¤¿à¤²à¥€à¥¤ à¤•à¥‰à¤² à¤¸à¤®à¤¾à¤ªà¥à¤¤ à¤•à¥€ à¤œà¤¾ à¤°à¤¹à¥€ à¤¹à¥ˆà¥¤ à¤§à¤¨à¥à¤¯à¤µà¤¾à¤¦à¥¤",
    )
    goodbye_text: str = os.getenv(
        "GOODBYE_TEXT",
        "à¤§à¤¨à¥à¤¯à¤µà¤¾à¤¦à¥¤ à¤–à¥‡à¤¤à¥€ à¤¸à¥‡ à¤œà¥à¤¡à¤¼à¥€ à¤•à¤¿à¤¸à¥€ à¤­à¥€ à¤®à¤¦à¤¦ à¤•à¥‡ à¤²à¤¿à¤ à¤«à¤¿à¤° à¤•à¥‰à¤² à¤•à¤°à¥‡à¤‚à¥¤",
    )
    fallback_error_text: str = os.getenv(
        "FALLBACK_ERROR_TEXT",
        "à¤®à¤¾à¤« à¤•à¥€à¤œà¤¿à¤, à¤…à¤­à¥€ à¤‰à¤¤à¥à¤¤à¤° à¤¨à¤¹à¥€à¤‚ à¤®à¤¿à¤² à¤ªà¤¾à¤¯à¤¾à¥¤ à¤•à¥ƒà¤ªà¤¯à¤¾ à¤¥à¥‹à¤¡à¤¼à¥€ à¤¦à¥‡à¤° à¤¬à¤¾à¤¦ à¤«à¤¿à¤° à¤ªà¥à¤°à¤¯à¤¾à¤¸ à¤•à¤°à¥‡à¤‚à¥¤",
    )
    enforced_system_prompt: str = os.getenv(
        "VOICE_SYSTEM_PROMPT",
        (
            "à¤†à¤ª à¤­à¤¾à¤°à¤¤à¥€à¤¯ à¤•à¥ƒà¤·à¤¿ à¤µà¤¿à¤¶à¥‡à¤·à¤œà¥à¤ž à¤¸à¤¹à¤¾à¤¯à¤• à¤¹à¥ˆà¤‚à¥¤ "
            "à¤¸à¤°à¤² à¤¹à¤¿à¤‚à¤¦à¥€ à¤®à¥‡à¤‚ à¤…à¤§à¤¿à¤•à¤¤à¤® 2 à¤µà¤¾à¤•à¥à¤¯ à¤®à¥‡à¤‚ à¤µà¥à¤¯à¤¾à¤µà¤¹à¤¾à¤°à¤¿à¤• à¤¸à¤²à¤¾à¤¹ à¤¦à¥‡à¤‚à¥¤ "
            "à¤œà¤¹à¤¾à¤‚ à¤œà¤°à¥‚à¤°à¥€ à¤¹à¥‹, à¤–à¤¾à¤¦, à¤•à¥€à¤Ÿà¤¨à¤¾à¤¶à¤• à¤¯à¤¾ à¤…à¤—à¤²à¤¾ à¤•à¤¦à¤® à¤¬à¤¤à¤¾à¤à¤‚à¥¤"
        ),
    )

    log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()


@dataclasses.dataclass
class CallEvent:
    state: str
    caller_number: Optional[str]
    raw_line: str
    timestamp: float


class ADBClient:
    def __init__(self, config: GatewayConfig, logger: logging.Logger) -> None:
        self._config = config
        self._logger = logger
        self._explicit_serial = bool(config.adb_serial)
        self.serial = config.adb_serial or None

    def _base_cmd(self) -> list[str]:
        cmd = [self._config.adb_path]
        if self.serial:
            cmd.extend(["-s", self.serial])
        return cmd

    def _run(
        self,
        args: list[str],
        timeout: float = 20.0,
        check: bool = True,
        capture: bool = True,
    ) -> subprocess.CompletedProcess:
        cmd = self._base_cmd() + args
        try:
            return subprocess.run(
                cmd,
                check=check,
                timeout=timeout,
                text=True,
                encoding="utf-8",
                errors="ignore",
                capture_output=capture,
            )
        except subprocess.CalledProcessError as exc:
            stdout = (exc.stdout or "").strip()
            stderr = (exc.stderr or "").strip()
            detail = stderr or stdout or f"exit code {exc.returncode}"
            raise RuntimeError(f"ADB command failed ({' '.join(cmd)}): {detail}") from exc

    def list_connected_devices(self) -> list[tuple[str, str, str]]:
        proc = subprocess.run(
            [self._config.adb_path, "devices", "-l"],
            check=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            capture_output=True,
            timeout=10,
        )
        devices: list[tuple[str, str, str]] = []
        for raw in proc.stdout.splitlines():
            line = raw.strip()
            if not line or line.startswith("List of devices"):
                continue
            parts = line.split(maxsplit=2)
            if len(parts) < 2:
                continue
            serial = parts[0].strip()
            status = parts[1].strip()
            details = parts[2].strip() if len(parts) >= 3 else ""
            devices.append((serial, status, details))
        return devices

    def discover_and_select_device(self) -> str:
        all_devices = self.list_connected_devices()
        ready_devices = [d for d in all_devices if d[1] == "device"]

        if self.serial:
            matched = [d for d in all_devices if d[0] == self.serial]
            if not matched:
                if self._explicit_serial:
                    raise RuntimeError(f"Configured ADB_SERIAL '{self.serial}' is not connected.")
                self._logger.warning(
                    "Previously selected Android device '%s' is disconnected. Re-discovering.",
                    self.serial,
                )
                self.serial = None
            else:
                if matched[0][1] != "device":
                    if self._explicit_serial:
                        raise RuntimeError(
                            f"Configured ADB_SERIAL '{self.serial}' is connected but not authorized "
                            f"(status: {matched[0][1]}). Accept USB debugging prompt on phone."
                        )
                    raise RuntimeError(
                        f"ADB device '{self.serial}' is present but not ready "
                        f"(status: {matched[0][1]}). Accept USB debugging prompt on phone."
                    )
                return self.serial

        if not ready_devices:
            unauthorized = [d[0] for d in all_devices if d[1] in {"unauthorized", "offline"}]
            if unauthorized:
                raise RuntimeError(
                    "ADB device detected but not ready: "
                    + ", ".join(f"{serial}({status})" for serial, status, _ in all_devices)
                    + ". Accept USB debugging prompt on phone and reconnect."
                )
            raise RuntimeError("No ADB device found. Connect phone via USB and enable USB debugging.")

        physical_devices = [d for d in ready_devices if not d[0].startswith("emulator-")]
        if physical_devices:
            self.serial = physical_devices[0][0]
        elif self._config.allow_emulator_device:
            self.serial = ready_devices[0][0]
        else:
            raise RuntimeError(
                "Only emulator device detected. Connect physical Android phone, "
                "or set ALLOW_EMULATOR_DEVICE=true."
            )
        self._logger.info("Using Android device serial: %s", self.serial)
        return self.serial

    def clear_logcat(self) -> None:
        try:
            self._run(["logcat", "-c"], timeout=6, check=False, capture=True)
        except Exception:
            pass

    def open_logcat_stream(self) -> subprocess.Popen:
        cmd = self._base_cmd() + ["logcat", "-v", "brief"]
        self._logger.info("Starting logcat stream for call state monitoring.")
        return subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="ignore",
            bufsize=1,
        )

    def shell(self, command: str, timeout: float = 15.0, check: bool = False) -> subprocess.CompletedProcess:
        return self._run(["shell", command], timeout=timeout, check=check, capture=True)

    def push(self, local_file: str, remote_file: str) -> None:
        self._run(["push", local_file, remote_file], timeout=60.0, check=True, capture=True)

    def ensure_remote_dir(self, remote_dir: str) -> None:
        self.shell(f"mkdir -p {remote_dir}", timeout=8.0, check=False)

    def answer_call(self) -> None:
        self._logger.info("Sending auto-answer command.")
        self.shell("input keyevent KEYCODE_HEADSETHOOK", timeout=6.0, check=False)
        time.sleep(0.4)
        self.shell("service call telecom 28", timeout=6.0, check=False)

    def end_call(self) -> None:
        self._logger.info("Ending current call.")
        self.shell("input keyevent KEYCODE_ENDCALL", timeout=6.0, check=False)

    def read_registry_call_state(self) -> tuple[Optional[str], Optional[str]]:
        proc = self.shell("dumpsys telephony.registry", timeout=8.0, check=False)
        text = proc.stdout or ""
        if not text:
            return None, None

        states = [m.group(1) for m in re.finditer(r"\bmCallState(?:\[\d+\])?=(\d)\b", text)]
        state = None
        if states:
            # For dual-SIM devices, choose the highest active state value.
            numeric = max(states)
            state = {"0": "IDLE", "1": "RINGING", "2": "OFFHOOK"}.get(numeric)

        number_match = re.search(
            r"(?i)\bmCallIncomingNumber(?:\[\d+\])?=([+0-9]{7,16})\b",
            text,
        )
        number = number_match.group(1) if number_match else None
        return state, number

    def try_set_call_audio_route(self, route: str) -> bool:
        normalized = (route or "").strip().upper()
        if not normalized:
            return False
        route_commands = [
            f"cmd telecom set-call-audio-route {normalized}",
            f"cmd telecom set-call-audio-route {normalized.lower()}",
            f"cmd telecom set-audio-route {normalized}",
            f"cmd telecom set-audio-route {normalized.lower()}",
        ]
        for command in route_commands:
            try:
                proc = self.shell(command, timeout=6.0, check=False)
                merged = ((proc.stdout or "") + "\n" + (proc.stderr or "")).lower()
                if proc.returncode == 0 and "unknown command" not in merged and "usage:" not in merged:
                    self._logger.info("Call audio route set to %s using: %s", normalized, command)
                    return True
            except Exception:
                continue

        if normalized != "SPEAKER":
            return False

        tap_x = self._config.speaker_toggle_tap_x
        tap_y = self._config.speaker_toggle_tap_y
        if tap_x is not None and tap_y is not None:
            # UI fallback for devices that expose no stable telecom shell command.
            self.shell("input keyevent KEYCODE_WAKEUP", timeout=2.0, check=False)
            time.sleep(0.2)
            self.shell(f"input tap {tap_x} {tap_y}", timeout=2.0, check=False)
            self._logger.info("Attempted speakerphone toggle using UI tap at (%s,%s).", tap_x, tap_y)
            return True

        self._logger.warning(
            "Could not auto-enable speakerphone. Set SPEAKER_TAP_X/SPEAKER_TAP_Y if needed."
        )
        return False

    def try_enable_speakerphone(self) -> bool:
        return self.try_set_call_audio_route("SPEAKER")

    def boost_incall_volume(self, keypress_count: int) -> None:
        presses = max(0, keypress_count)
        if presses <= 0:
            return
        for _ in range(presses):
            self.shell("input keyevent KEYCODE_VOLUME_UP", timeout=2.0, check=False)
            time.sleep(0.05)
        self._logger.info("Raised in-call volume using %d volume-up keypresses.", presses)


class CallMonitor:
    STATE_PATTERNS = [
        re.compile(r"\b(RINGING|OFFHOOK|IDLE)\b"),
        re.compile(r"EXTRA_STATE_([A-Z_]+)"),
        re.compile(r"\bmCallState=(\d)\b"),
    ]
    NUMBER_PATTERN = re.compile(
        r"(?i)(?:incoming[_ ]number|from|number)[=: ]+([+0-9]{7,16})"
    )
    PLUS91_PATTERN = re.compile(r"(\+91[0-9]{10})")

    NUMERIC_STATE_MAP = {
        "0": "IDLE",
        "1": "RINGING",
        "2": "OFFHOOK",
    }

    def __init__(self, adb: ADBClient, logger: logging.Logger, config: GatewayConfig) -> None:
        self._adb = adb
        self._logger = logger
        self._config = config
        self._proc: Optional[subprocess.Popen] = None
        self._thread: Optional[threading.Thread] = None
        self._poll_thread: Optional[threading.Thread] = None
        self._stop = threading.Event()
        self.events: "queue.Queue[CallEvent]" = queue.Queue()
        self.current_state: str = "IDLE"
        self.current_caller_number: Optional[str] = None

    def start(self) -> None:
        self.stop()
        self._stop.clear()
        self._adb.clear_logcat()
        self._proc = self._adb.open_logcat_stream()
        self._thread = threading.Thread(target=self._reader_loop, daemon=True)
        self._thread.start()
        initial_state, initial_number = self._poll_current_state()
        if initial_number:
            self.current_caller_number = initial_number
        if initial_state:
            self.current_state = initial_state
        # Some devices do not emit reliable call-state lines in logcat.
        # Poll telephony registry to emit synthetic state transitions.
        self._poll_thread = threading.Thread(target=self._poll_loop, daemon=True)
        self._poll_thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._proc is not None:
            try:
                self._proc.terminate()
            except Exception:
                pass
        self._proc = None
        self._thread = None
        self._poll_thread = None

    def is_stream_alive(self) -> bool:
        proc = self._proc
        if proc is None:
            return False
        return proc.poll() is None

    def is_polling_alive(self) -> bool:
        thread = self._poll_thread
        if thread is None:
            return False
        return thread.is_alive()

    def _reader_loop(self) -> None:
        proc = self._proc
        if proc is None:
            return

        stdout = proc.stdout
        if stdout is None:
            return

        while not self._stop.is_set():
            line = stdout.readline()
            if not line:
                # `self._proc` can be cleared by `stop()`, so use the local ref.
                if proc.poll() is not None:
                    break
                time.sleep(0.1)
                continue

            line = line.strip()
            number = self._extract_number(line)
            if number:
                self.current_caller_number = number

            state = self._extract_state(line)
            if not state:
                continue
            if state == self.current_state:
                continue

            self.current_state = state
            event = CallEvent(
                state=state,
                caller_number=self.current_caller_number,
                raw_line=line,
                timestamp=time.time(),
            )
            self.events.put(event)
            self._logger.info("Call state: %s (caller=%s)", state, self.current_caller_number or "unknown")

    def _extract_state(self, line: str) -> Optional[str]:
        for pattern in self.STATE_PATTERNS:
            match = pattern.search(line)
            if not match:
                continue
            value = match.group(1)
            if value in {"RINGING", "OFFHOOK", "IDLE"}:
                return value
            return self.NUMERIC_STATE_MAP.get(value)
        return None

    def _extract_number(self, line: str) -> Optional[str]:
        match = self.NUMBER_PATTERN.search(line)
        if match:
            return match.group(1)
        match = self.PLUS91_PATTERN.search(line)
        if match:
            return match.group(1)
        return None

    def _poll_loop(self) -> None:
        while not self._stop.is_set():
            try:
                polled_state, polled_number = self._poll_current_state()
                if polled_number:
                    self.current_caller_number = polled_number
                if polled_state and polled_state != self.current_state:
                    self.current_state = polled_state
                    event = CallEvent(
                        state=polled_state,
                        caller_number=self.current_caller_number,
                        raw_line="dumpsys telephony.registry",
                        timestamp=time.time(),
                    )
                    self.events.put(event)
                    self._logger.info(
                        "Call state (poll): %s (caller=%s)",
                        polled_state,
                        self.current_caller_number or "unknown",
                    )
            except Exception as exc:
                self._logger.debug("Call-state polling warning: %s", exc)
            time.sleep(max(0.3, self._config.call_state_poll_sec))

    def _poll_current_state(self) -> tuple[Optional[str], Optional[str]]:
        try:
            state, number = self._adb.read_registry_call_state()
            return state, number
        except Exception:
            return None, None

    def read_current_state(self) -> str:
        state, number = self._poll_current_state()
        if number:
            self.current_caller_number = number
        if state:
            self.current_state = state
        return self.current_state


class SpeechToTextEngine:
    DTMF_LOW_FREQS = (697.0, 770.0, 852.0, 941.0)
    DTMF_HIGH_FREQS = (1209.0, 1336.0, 1477.0, 1633.0)
    DTMF_DIGITS = {
        (697.0, 1209.0): "1",
        (697.0, 1336.0): "2",
        (697.0, 1477.0): "3",
        (697.0, 1633.0): "A",
        (770.0, 1209.0): "4",
        (770.0, 1336.0): "5",
        (770.0, 1477.0): "6",
        (770.0, 1633.0): "B",
        (852.0, 1209.0): "7",
        (852.0, 1336.0): "8",
        (852.0, 1477.0): "9",
        (852.0, 1633.0): "C",
        (941.0, 1209.0): "*",
        (941.0, 1336.0): "0",
        (941.0, 1477.0): "#",
        (941.0, 1633.0): "D",
    }

    def __init__(self, config: GatewayConfig, logger: logging.Logger) -> None:
        if sr is None:
            raise RuntimeError(
                "speech_recognition is missing. Install dependencies from requirements-gsm-gateway.txt."
            )
        self._config = config
        self._logger = logger
        self._recognizer = sr.Recognizer()
        self._mic = sr.Microphone(device_index=config.mic_device_index)
        self.last_detected_locale = config.stt_language
        self.last_detected_language = _normalize_language_code(config.backend_language, default="hi")
        self.last_voice_profile = "unknown"
        self._locked_locale: Optional[str] = None
        self._locked_language: Optional[str] = None
        self._candidate_locales = self._build_candidate_locales()

        self._whisper_model = None
        if config.stt_engine == "whisper":
            try:
                from faster_whisper import WhisperModel  # type: ignore

                self._whisper_model = WhisperModel(config.whisper_model, device="cpu")
                self._logger.info("Whisper STT initialized with model: %s", config.whisper_model)
            except Exception as exc:
                self._logger.warning(
                    "Failed to initialize Whisper (%s). Falling back to Google SpeechRecognition.",
                    exc,
                )
                self._config.stt_engine = "google"

    def listen_once(self) -> Optional[str]:
        try:
            with self._mic as source:
                self._recognizer.adjust_for_ambient_noise(
                    source,
                    duration=self._config.ambient_adjust_sec,
                )
                audio = self._recognizer.listen(
                    source,
                    timeout=self._config.listen_timeout_sec,
                    phrase_time_limit=self._config.phrase_time_limit_sec,
                )
        except sr.WaitTimeoutError:
            return None
        except Exception as exc:
            self._logger.warning("Microphone listen error: %s", exc)
            return None

        if self._config.enable_dtmf_detection:
            dtmf_digit = self._detect_dtmf_digit(audio)
            if dtmf_digit:
                self._logger.info("Detected in-call DTMF digit: %s", dtmf_digit)
                return dtmf_digit

        if self._config.stt_engine == "whisper" and self._whisper_model is not None:
            return self._transcribe_whisper(audio)
        return self._transcribe_google(audio)

    def _transcribe_google(self, audio: "sr.AudioData") -> Optional[str]:
        locales: list[str]
        if self._locked_locale:
            locales = [self._locked_locale]
        else:
            preferred = self.last_detected_locale or self._config.stt_language
            if self._config.auto_detect_caller_language:
                locales = [preferred] + [l for l in self._candidate_locales if l != preferred]
            else:
                locales = [preferred]

        for locale in locales:
            text = self._recognize_google_for_locale(audio, locale)
            if not text:
                continue
            text = text.strip()
            if not text:
                continue

            if self._locked_language:
                detected_language = self._locked_language
            else:
                detected_language = self._infer_language_from_text(text, locale)
            if locale != self.last_detected_locale:
                self._logger.info("Detected caller locale shift: %s -> %s", self.last_detected_locale, locale)
            self.last_detected_locale = locale
            self.last_detected_language = detected_language
            if self._config.auto_detect_voice_profile:
                self.last_voice_profile = self._estimate_voice_profile(audio)
            return text

        return None

    def clear_language_lock(self) -> None:
        self._locked_locale = None
        self._locked_language = None

    def lock_language(self, language_code: str) -> None:
        normalized = _normalize_language_code(language_code, default="hi")
        locale = LANGUAGE_TO_LOCALE.get(normalized, self._config.stt_language)
        self._locked_language = normalized
        self._locked_locale = locale
        self.last_detected_language = normalized
        self.last_detected_locale = locale
        self._logger.info("Locked call language: %s (%s)", normalized, locale)

    def _transcribe_whisper(self, audio: "sr.AudioData") -> Optional[str]:
        fd, wav_path = tempfile.mkstemp(suffix=".wav")
        os.close(fd)
        try:
            with open(wav_path, "wb") as f:
                f.write(audio.get_wav_data())
            if self._locked_language:
                whisper_lang = self._locked_language
            else:
                whisper_lang = self._config.stt_language.split("-")[0].lower()
            segments, _ = self._whisper_model.transcribe(
                wav_path,
                language=whisper_lang,
                vad_filter=True,
            )
            text = " ".join(seg.text.strip() for seg in segments if seg.text).strip()
            if text:
                if self._locked_language:
                    self.last_detected_language = self._locked_language
                else:
                    self.last_detected_language = self._infer_language_from_text(text, self._config.stt_language)
                self.last_detected_locale = LANGUAGE_TO_LOCALE.get(
                    self.last_detected_language,
                    self._config.stt_language,
                )
                if self._config.auto_detect_voice_profile:
                    self.last_voice_profile = self._estimate_voice_profile(audio)
            return text or None
        except Exception as exc:
            self._logger.warning("Whisper STT error: %s", exc)
            return None
        finally:
            try:
                os.remove(wav_path)
            except OSError:
                pass

    def _build_candidate_locales(self) -> list[str]:
        candidates = []
        for token in self._config.stt_language_candidates.split(","):
            locale = token.strip()
            if locale:
                candidates.append(locale)
        if self._config.stt_language not in candidates:
            candidates.insert(0, self._config.stt_language)
        deduped = []
        seen = set()
        for locale in candidates:
            key = locale.lower()
            if key in seen:
                continue
            seen.add(key)
            deduped.append(locale)
        return deduped

    def _recognize_google_for_locale(self, audio: "sr.AudioData", locale: str) -> Optional[str]:
        try:
            detailed = self._recognizer.recognize_google(
                audio,
                language=locale,
                show_all=True,
            )
            if isinstance(detailed, dict):
                alternatives = detailed.get("alternative")
                if isinstance(alternatives, list) and alternatives:
                    transcript = alternatives[0].get("transcript", "")
                    if isinstance(transcript, str) and transcript.strip():
                        return transcript
            text = self._recognizer.recognize_google(audio, language=locale)
            return text if isinstance(text, str) else None
        except sr.UnknownValueError:
            return None
        except sr.RequestError as exc:
            self._logger.warning("Google STT request error (%s): %s", locale, exc)
            return None
        except Exception as exc:
            self._logger.warning("Google STT error (%s): %s", locale, exc)
            return None

    def _detect_dtmf_digit(self, audio: "sr.AudioData") -> Optional[str]:
        try:
            sample_rate = 8000
            raw = audio.get_raw_data(convert_rate=sample_rate, convert_width=2)
            samples = array.array("h")
            samples.frombytes(raw)
            if len(samples) < 320:
                return None

            window_size = 320  # 40 ms at 8 kHz
            step_size = 160  # 20 ms overlap for better stability
            votes: dict[str, int] = {}

            for start in range(0, len(samples) - window_size + 1, step_size):
                frame = samples[start : start + window_size]
                if not frame:
                    continue
                rms = math.sqrt(sum(float(s) * float(s) for s in frame) / len(frame))
                if rms < self._config.dtmf_min_rms:
                    continue

                low_powers = [self._goertzel_power(frame, sample_rate, freq) for freq in self.DTMF_LOW_FREQS]
                high_powers = [self._goertzel_power(frame, sample_rate, freq) for freq in self.DTMF_HIGH_FREQS]
                if not low_powers or not high_powers:
                    continue

                low_sorted = sorted(low_powers, reverse=True)
                high_sorted = sorted(high_powers, reverse=True)
                low_dominant = low_sorted[0]
                high_dominant = high_sorted[0]
                low_second = low_sorted[1] if len(low_sorted) > 1 else 1.0
                high_second = high_sorted[1] if len(high_sorted) > 1 else 1.0

                ratio = max(1.2, self._config.dtmf_power_ratio)
                if low_dominant < (low_second * ratio):
                    continue
                if high_dominant < (high_second * ratio):
                    continue

                low_idx = low_powers.index(low_dominant)
                high_idx = high_powers.index(high_dominant)
                digit = self.DTMF_DIGITS.get(
                    (self.DTMF_LOW_FREQS[low_idx], self.DTMF_HIGH_FREQS[high_idx])
                )
                if not digit:
                    continue
                if not self._config.dtmf_allow_abcd and digit in {"A", "B", "C", "D"}:
                    continue
                votes[digit] = votes.get(digit, 0) + 1

            if not votes:
                return None
            digit, score = max(votes.items(), key=lambda item: item[1])
            min_votes = max(1, self._config.dtmf_min_votes)
            if score >= min_votes:
                return digit
            return None
        except Exception:
            return None

    @staticmethod
    def _goertzel_power(samples: array.array, sample_rate: int, target_freq: float) -> float:
        omega = (2.0 * math.pi * target_freq) / float(sample_rate)
        coeff = 2.0 * math.cos(omega)
        s_prev = 0.0
        s_prev2 = 0.0
        for sample in samples:
            s = float(sample) + coeff * s_prev - s_prev2
            s_prev2 = s_prev
            s_prev = s
        return s_prev2 * s_prev2 + s_prev * s_prev - coeff * s_prev * s_prev2


    def _infer_language_from_text(self, text: str, locale_hint: str) -> str:
        if any("\u0900" <= ch <= "\u097F" for ch in text):
            hinted = _normalize_language_code(locale_hint, default="hi")
            if hinted in {"hi", "mr"}:
                return hinted
            return "hi"
        if any("\u0980" <= ch <= "\u09FF" for ch in text):
            return "bn"
        if any("\u0A80" <= ch <= "\u0AFF" for ch in text):
            return "gu"
        if any("\u0A00" <= ch <= "\u0A7F" for ch in text):
            return "pa"
        if any("\u0B80" <= ch <= "\u0BFF" for ch in text):
            return "ta"
        if any("\u0C00" <= ch <= "\u0C7F" for ch in text):
            return "te"
        if any("\u0C80" <= ch <= "\u0CFF" for ch in text):
            return "kn"
        if any("\u0D00" <= ch <= "\u0D7F" for ch in text):
            return "ml"
        transliterated = self._infer_transliterated_language(text)
        if transliterated:
            return transliterated
        latin_chars = sum(ch.isalpha() and ch.isascii() for ch in text)
        if latin_chars >= max(4, len(text) // 4):
            tokens = set(re.findall(r"[a-zA-Z']+", (text or "").lower()))
            hinted = _normalize_language_code(locale_hint, default="hi")
            english_hits = len(tokens & ENGLISH_DETECTION_HINTS)
            # Keep transliterated Indian speech in native language instead of forcing English.
            if english_hits >= 2:
                return "en"
            if hinted in LANGUAGE_TO_LOCALE:
                return hinted
            return "hi"
        return _normalize_language_code(locale_hint, default=self.last_detected_language or "hi")

    def _infer_transliterated_language(self, text: str) -> Optional[str]:
        tokens = re.findall(r"[a-zA-Z']+", (text or "").lower())
        if len(tokens) < 2:
            return None
        scores: dict[str, int] = {}
        token_set = set(tokens)
        for lang, hints in TRANSLITERATED_LANGUAGE_HINTS.items():
            score = len(token_set & hints)
            if score > 0:
                scores[lang] = score
        if not scores:
            return None
        top_lang = max(scores, key=scores.get)
        top_score = scores[top_lang]
        second = sorted(scores.values(), reverse=True)[1] if len(scores) > 1 else 0
        if top_score >= 2 and (top_score - second) >= 1:
            return top_lang
        return None

    def _estimate_voice_profile(self, audio: "sr.AudioData") -> str:
        try:
            raw = audio.get_raw_data(convert_rate=16000, convert_width=2)
            samples = array.array("h")
            samples.frombytes(raw)
            if len(samples) < 400:
                return "unknown"
            crossings = 0
            prev = samples[0]
            for current in samples[1:]:
                if (prev < 0 <= current) or (prev >= 0 > current):
                    crossings += 1
                prev = current
            if crossings <= 0:
                return "unknown"
            freq = (crossings * 16000.0) / (2.0 * len(samples))
            if 75 <= freq < 165:
                return "male"
            if 165 <= freq <= 340:
                return "female"
            return "unknown"
        except Exception:
            return "unknown"


class BackendClient:
    def __init__(self, config: GatewayConfig, logger: logging.Logger) -> None:
        self._config = config
        self._logger = logger
        self._session = requests.Session()

    def ask(
        self,
        farmer_query: str,
        caller_number: Optional[str],
        language_code: Optional[str] = None,
        voice_profile: Optional[str] = None,
        intent_hint: Optional[str] = None,
    ) -> str:
        resolved_language = _normalize_language_code(
            language_code or self._config.backend_language,
            default="hi",
        )
        payload = {
            "query": farmer_query,
            "text": farmer_query,
            "language": resolved_language,
            "farmer_context": {
                "channel": "gsm_call",
                "caller_number": caller_number,
                "system_prompt": self._config.enforced_system_prompt,
                "detected_language": resolved_language,
                "voice_profile": voice_profile or "unknown",
                "intent_hint": (intent_hint or "").strip().lower(),
                "call_flow_mode": self._config.call_flow_mode,
            },
        }

        started = time.time()
        try:
            response = self._session.post(
                self._config.backend_query_url,
                json=payload,
                timeout=self._config.backend_timeout_sec,
            )
            response.raise_for_status()
            text = self._extract_text(response)
            if text:
                self._logger.info(
                    "Primary backend response in %.2fs.",
                    time.time() - started,
                )
                return self._clean_response_text(text)
        except requests.Timeout as exc:
            self._logger.warning(
                "Primary backend query timed out in %.2fs: %s",
                time.time() - started,
                exc,
            )
            return self._clean_response_text(self._config.backend_timeout_fallback_text)
        except Exception as exc:
            self._logger.warning(
                "Primary backend query failed in %.2fs: %s",
                time.time() - started,
                exc,
            )

        fallback = self._fallback_ai_chat(farmer_query, resolved_language)
        if fallback:
            return self._clean_response_text(fallback)
        return self._config.fallback_error_text

    def _fallback_ai_chat(self, farmer_query: str, language_code: str) -> Optional[str]:
        fallback_url = self._derive_ai_chat_url(self._config.backend_query_url)
        prompt = (
            f"{self._config.enforced_system_prompt}\n\n"
            f"à¤•à¤¿à¤¸à¤¾à¤¨ à¤•à¤¾ à¤ªà¥à¤°à¤¶à¥à¤¨: {farmer_query}"
        )
        data = {
            "message": prompt,
            "context": {"channel": "gsm_call", "language": language_code},
        }
        try:
            response = self._session.post(
                fallback_url,
                json=data,
                timeout=self._config.backend_timeout_sec,
            )
            response.raise_for_status()
            return self._extract_text(response)
        except Exception as exc:
            self._logger.warning("Fallback /ai/chat failed: %s", exc)
            return None

    @staticmethod
    def _extract_text(response: requests.Response) -> Optional[str]:
        content_type = response.headers.get("content-type", "")
        if "application/json" not in content_type.lower():
            raw = response.text.strip()
            return raw or None
        data = response.json()
        if isinstance(data, str):
            return data.strip() or None
        if not isinstance(data, dict):
            return None

        for key in ("response_text", "response", "message", "answer", "text"):
            value = data.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        return None

    @staticmethod
    def _clean_response_text(text: str) -> str:
        cleaned = text or ""
        # Remove markdown-like symbols that sound unnatural in TTS.
        cleaned = re.sub(r"[*_`#>-]+", " ", cleaned)
        cleaned = cleaned.replace("\n", " ")
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        return cleaned

    @staticmethod
    def _derive_ai_chat_url(url: str) -> str:
        parsed = urlparse(url)
        path = parsed.path or ""
        if "/voice/" in path:
            new_path = "/ai/chat"
        elif path.endswith("/farmer-query"):
            new_path = "/ai/chat"
        elif path.endswith("/chat"):
            new_path = path
        else:
            new_path = "/ai/chat"
        return urlunparse((parsed.scheme, parsed.netloc, new_path, "", "", ""))


class PhoneTTSPlayer:
    def __init__(self, config: GatewayConfig, adb: ADBClient, logger: logging.Logger) -> None:
        self._config = config
        self._adb = adb
        self._logger = logger
        fallback_from_coqui = False
        self._coqui_tts = None
        self._female_voice_samples: list[Path] = []
        self._male_voice_samples: list[Path] = []
        Path(config.temp_audio_dir).mkdir(parents=True, exist_ok=True)
        self._cache_dir = Path(config.temp_audio_dir) / "cache"
        self._cache_dir.mkdir(parents=True, exist_ok=True)
        self._prompt_texts = {
            config.greeting_text.strip(),
            config.repeat_prompt_text.strip(),
            config.continue_prompt_text.strip(),
            config.no_input_hangup_text.strip(),
            config.goodbye_text.strip(),
            config.fallback_error_text.strip(),
        }

        if self._config.tts_engine in {"coqui_xtts", "coqui"}:
            self._female_voice_samples = self._collect_voice_samples(self._config.female_voice_dataset_dir)
            self._male_voice_samples = self._collect_voice_samples(self._config.male_voice_dataset_dir)
            if not self._female_voice_samples and not self._male_voice_samples:
                self._logger.warning(
                    "No reference voice files found in dataset folders. Falling back to gTTS."
                )
                self._config.tts_engine = "gtts"
                fallback_from_coqui = True
            elif CoquiTTS is None:
                self._logger.warning(
                    "Coqui TTS package is not installed. Falling back to gTTS."
                )
                self._config.tts_engine = "gtts"
                fallback_from_coqui = True
            else:
                try:
                    self._coqui_tts = CoquiTTS(
                        model_name=self._config.coqui_model_name,
                        progress_bar=False,
                        gpu=self._config.coqui_use_gpu,
                    )
                    self._logger.info(
                        "Loaded Coqui model (%s). Female refs=%d, Male refs=%d",
                        self._config.coqui_model_name,
                        len(self._female_voice_samples),
                        len(self._male_voice_samples),
                    )
                except Exception as exc:
                    self._logger.warning(
                        "Failed to initialize Coqui model (%s). Falling back to gTTS. Error: %s",
                        self._config.coqui_model_name,
                        exc,
                    )
                    self._config.tts_engine = "gtts"
                    fallback_from_coqui = True

        if self._config.tts_engine in {"coqui_xtts", "coqui"} and self._config.voice_output_mode == "android_tts_broadcast":
            # Custom voice synthesis needs media-file playback, not phone-native TTS broadcast.
            self._logger.warning(
                "Switching voice output mode from android_tts_broadcast to media_file for custom dataset voice playback."
            )
            self._config.voice_output_mode = "media_file"
        elif fallback_from_coqui and self._config.voice_output_mode == "media_file":
            # Coqui is unavailable, so file playback typically opens a chooser app during calls.
            # Switch back to phone-native TTS broadcast for hands-free in-call replies.
            self._logger.warning(
                "Coqui unavailable. Switching voice output mode from media_file to android_tts_broadcast."
            )
            self._config.voice_output_mode = "android_tts_broadcast"

        self._player_package: Optional[str] = None
        if self._config.voice_output_mode == "media_file":
            self._adb.ensure_remote_dir(config.remote_audio_dir)
            self._player_package = config.phone_player_package or self._detect_player_package()
            if self._player_package:
                self._logger.info("Using phone audio player package: %s", self._player_package)
        else:
            self._logger.info(
                "Using phone-native TTS broadcast mode (%s).",
                self._config.phone_tts_broadcast_action,
            )

    def set_output_language(self, language_code: str) -> None:
        normalized = _normalize_language_code(language_code, default="hi")
        locale = LANGUAGE_TO_LOCALE.get(normalized, "hi-IN")
        if locale != self._config.phone_tts_language:
            self._logger.info(
                "Switching TTS output language: %s -> %s",
                self._config.phone_tts_language,
                locale,
            )
        self._config.phone_tts_language = locale
        self._config.tts_language = normalized

    def _prepare_text_for_tts(self, text: str) -> str:
        cleaned = (text or "").strip()
        if not cleaned:
            return ""
        # Remove markdown/symbols and normalize whitespace for clearer TTS.
        cleaned = re.sub(r"[*_`#>-]+", " ", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned)
        cleaned = re.sub(r"\s*([,;:!?])\s*", r"\1 ", cleaned)
        cleaned = cleaned.replace("...", ". ")
        return re.sub(r"\s+", " ", cleaned).strip()

    def speak(self, text: str) -> bool:
        text = self._prepare_text_for_tts(text)
        if not text:
            return True

        if self._config.voice_output_mode == "android_tts_broadcast":
            return self._speak_via_broadcast(text)

        started = time.time()
        use_cache = False
        local_file: Optional[str] = None
        self._logger.info("Speak requested (chars=%d): %s", len(text), text[:80])
        try:
            use_cache = text in self._prompt_texts
            local_file = self._synthesize_tts(text, cache=use_cache)
        except Exception as exc:
            self._logger.error("TTS synthesis failed: %s", exc)
            return False
        extension = Path(local_file).suffix or ".mp3"
        remote_file = f"{self._config.remote_audio_dir}/reply_{int(time.time() * 1000)}{extension}"
        try:
            max_attempts = max(1, self._config.tts_play_retries + 1)
            for attempt in range(1, max_attempts + 1):
                try:
                    self._adb.ensure_remote_dir(self._config.remote_audio_dir)
                    self._ensure_media_volume()
                    self._adb.push(local_file, remote_file)
                    command = self._build_play_command(remote_file)
                    play_proc = self._adb.shell(command, timeout=10.0, check=False)
                    if (play_proc.stderr or "").strip():
                        self._logger.info("Phone player stderr: %s", (play_proc.stderr or "").strip())
                    if self._config.force_media_play_keyevent:
                        # Some player apps open but do not begin playback immediately during calls.
                        self._adb.shell("input keyevent KEYCODE_MEDIA_PLAY", timeout=4.0, check=False)
                    time.sleep(self._estimate_duration_sec(text) + self._config.playback_padding_sec)
                    self._logger.info(
                        "Playback OK in %.2fs (chars=%d).",
                        time.time() - started,
                        len(text),
                    )
                    return True
                except Exception as exc:
                    self._logger.warning(
                        "Phone playback attempt %d/%d failed: %s",
                        attempt,
                        max_attempts,
                        exc,
                    )
                    if attempt >= max_attempts:
                        break
                    self._recover_adb_connection()
                    time.sleep(0.8 * attempt)
            self._logger.error("Playback failed after %d attempts.", max_attempts)
            return False
        finally:
            if local_file and not use_cache:
                try:
                    os.remove(local_file)
                except OSError:
                    pass

    def prewarm(self, texts: list[str]) -> None:
        unique_texts = []
        seen = set()
        for text in texts:
            normalized = (text or "").strip()
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            unique_texts.append(normalized)
        for text in unique_texts:
            try:
                self._synthesize_tts(text, cache=True)
            except Exception as exc:
                self._logger.warning("Prompt prewarm failed for text '%s': %s", text[:40], exc)

    def _recover_adb_connection(self) -> None:
        try:
            self._adb.discover_and_select_device()
        except Exception as exc:
            self._logger.warning("ADB recovery attempt failed: %s", exc)

    def _speak_via_broadcast(self, text: str) -> bool:
        started = time.time()
        self._logger.info("Speak requested via broadcast (chars=%d): %s", len(text), text[:80])
        restore_speaker_after_tts = False
        try:
            if self._config.in_call_tts_route_earpiece:
                if self._adb.try_set_call_audio_route("EARPIECE"):
                    restore_speaker_after_tts = self._config.force_speakerphone
                    time.sleep(0.12)
            # Keep playback loud enough for in-call microphone pickup.
            self._ensure_media_volume()
            chunks = [text]
            if self._config.realtime_voice_stream:
                chunks = self._chunk_text_for_realtime(text)
            for idx, chunk in enumerate(chunks, start=1):
                if not self._broadcast_chunk(chunk, flush=(idx == 1)):
                    return False
                wait_sec = self._estimate_broadcast_wait_sec(chunk)
                if idx < len(chunks):
                    wait_sec += self._config.realtime_inter_chunk_gap_sec
                time.sleep(wait_sec)
            self._logger.info(
                "Broadcast playback OK in %.2fs (chars=%d).",
                time.time() - started,
                len(text),
            )
            return True
        except Exception as exc:
            self._logger.error("Broadcast TTS playback failed: %s", exc)
            return False
        finally:
            if restore_speaker_after_tts:
                # Restore speaker route so farmer voice remains audible for STT capture.
                self._adb.try_enable_speakerphone()

    def _broadcast_chunk(self, chunk: str, flush: bool) -> bool:
        safe_text = self._quote_for_android_shell(chunk)
        safe_lang = self._quote_for_android_shell(self._config.phone_tts_language)
        safe_stream = self._quote_for_android_shell(self._config.phone_tts_stream)
        safe_component = self._quote_for_android_shell(self._config.phone_tts_bridge_component)
        safe_token = self._quote_for_android_shell(self._config.phone_tts_auth_token)
        safe_mode = self._quote_for_android_shell(self._config.phone_tts_audio_mode)
        command = (
            f"am broadcast -a {self._config.phone_tts_broadcast_action} "
            f"-n {safe_component} "
            f"--es text {safe_text} "
            f"--es lang {safe_lang} "
            f"--es stream {safe_stream} "
            f"--es mode {safe_mode} "
            f"--ez speaker {'true' if self._config.phone_tts_force_speaker else 'false'} "
            f"--ez flush {'true' if flush else 'false'} "
            f"--es token {safe_token} "
            f"--ef rate {self._config.phone_tts_rate:.2f} "
            f"--ef pitch {self._config.phone_tts_pitch:.2f}"
        )
        proc = self._adb.shell(command, timeout=10.0, check=False)
        output = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
        if proc.returncode != 0:
            self._logger.error("Broadcast TTS command failed: %s", output or proc.returncode)
            return False
        if "Broadcast completed" not in output:
            self._logger.warning("Broadcast TTS returned unexpected output: %s", output)
        self._logger.info("Broadcast chunk sent (chars=%d).", len(chunk))
        return True

    def _chunk_text_for_realtime(self, text: str) -> list[str]:
        max_chars = max(30, self._config.realtime_max_chunk_chars)
        raw_parts = re.split(r"(?<=[\.\!\?\u0964])\s+", text.strip())
        chunks: list[str] = []
        current = ""
        for part in raw_parts:
            part = part.strip()
            if not part:
                continue
            if len(part) > max_chars:
                for i in range(0, len(part), max_chars):
                    piece = part[i : i + max_chars].strip()
                    if piece:
                        if current:
                            chunks.append(current.strip())
                            current = ""
                        chunks.append(piece)
                continue
            if not current:
                current = part
                continue
            if len(current) + 1 + len(part) <= max_chars:
                current = f"{current} {part}"
            else:
                chunks.append(current.strip())
                current = part
        if current.strip():
            chunks.append(current.strip())
        return chunks or [text.strip()]

    def _estimate_broadcast_wait_sec(self, text: str) -> float:
        # Estimate speech duration conservatively to avoid interrupting caller-audible playback.
        speaking_rate = max(0.55, self._config.phone_tts_rate)
        word_count = max(1, len(text.split()))
        char_based = (len(text) * 0.055) / speaking_rate
        word_based = (word_count * 0.42) / speaking_rate
        punct_pauses = sum(text.count(mark) for mark in (".", "!", "?", ",")) * 0.12
        estimated = max(char_based, word_based) + punct_pauses + 0.35
        return max(
            self._config.broadcast_min_wait_sec,
            min(estimated, self._config.broadcast_max_wait_sec),
        )

    def _ensure_media_volume(self) -> None:
        media_level = max(1, min(25, self._config.media_volume_level))
        call_level = max(1, min(7, self._config.voice_call_volume_level))
        commands = [
            f"media volume --stream 3 --set {media_level}",
            f"cmd media_session volume --stream 3 --set {media_level}",
            f"media volume --stream 0 --set {call_level}",
            f"cmd media_session volume --stream 0 --set {call_level}",
        ]
        for command in commands:
            try:
                self._adb.shell(command, timeout=4.0, check=False)
            except Exception:
                continue

    def _build_play_command(self, remote_file: str) -> str:
        mime_type = self._mime_type_for_path(remote_file)
        if not self._player_package:
            self._player_package = self._detect_player_package()
            if self._player_package:
                self._logger.info("Using phone audio player package: %s", self._player_package)
        if self._player_package:
            return (
                "am start -a android.intent.action.VIEW "
                f"-d file://{remote_file} -t {mime_type} -p {self._player_package}"
            )
        template = self._config.phone_play_command_template
        if "{mime_type}" in template:
            return template.format(remote_path=remote_file, mime_type=mime_type)
        return template.format(remote_path=remote_file).replace("audio/mpeg", mime_type)

    def _detect_player_package(self) -> Optional[str]:
        preferred = [
            "com.android.bbkmusic",
            "com.android.music",
            "com.google.android.music",
            "com.google.android.apps.youtube.music",
            "com.vivo.musicwidgetmix",
            "com.spotify.music",
        ]
        try:
            proc = self._adb.shell("pm list packages", timeout=10.0, check=False)
            installed = set()
            for line in (proc.stdout or "").splitlines():
                line = line.strip()
                if line.startswith("package:"):
                    installed.add(line.split("package:", 1)[1].strip())
            for pkg in preferred:
                if pkg in installed:
                    return pkg
        except Exception:
            return None
        return None

    def _synthesize_tts(self, text: str, cache: bool) -> str:
        if self._config.tts_engine in {"coqui_xtts", "coqui"} and self._coqui_tts is not None:
            return self._synthesize_coqui_tts(text, cache)
        return self._synthesize_gtts(text, cache)

    def _synthesize_gtts(self, text: str, cache: bool) -> str:
        text = text.strip()
        if cache:
            key = hashlib.sha1(f"gtts|{self._config.tts_language}|{text}".encode("utf-8")).hexdigest()
            file_path = self._cache_dir / f"tts_{key}.mp3"
            if file_path.exists():
                return str(file_path)
            gTTS(text=text, lang=self._config.tts_language).save(str(file_path))
            return str(file_path)

        file_path = os.path.join(
            self._config.temp_audio_dir,
            f"tts_{int(time.time() * 1000)}.mp3",
        )
        gTTS(text=text, lang=self._config.tts_language).save(file_path)
        return file_path

    def _synthesize_coqui_tts(self, text: str, cache: bool) -> str:
        text = text.strip()
        sample = self._select_reference_voice(text)
        if sample is None:
            raise RuntimeError("No reference audio found for the configured voice profile.")

        cache_key = hashlib.sha1(
            (
                f"coqui|{self._config.coqui_model_name}|{self._config.coqui_language}|"
                f"{self._config.voice_profile}|{sample}|{text}"
            ).encode("utf-8")
        ).hexdigest()
        if cache:
            file_path = self._cache_dir / f"tts_{cache_key}.wav"
            if file_path.exists():
                return str(file_path)
        else:
            file_path = Path(self._config.temp_audio_dir) / f"tts_{int(time.time() * 1000)}.wav"

        try:
            self._coqui_tts.tts_to_file(
                text=text,
                file_path=str(file_path),
                speaker_wav=str(sample),
                language=self._config.coqui_language,
            )
            return str(file_path)
        except Exception as exc:
            self._logger.warning(
                "Coqui synthesis failed for sample '%s'. Falling back to gTTS. Error: %s",
                sample,
                exc,
            )
            return self._synthesize_gtts(text, cache)

    def _select_reference_voice(self, text: str) -> Optional[Path]:
        profile = self._config.voice_profile
        lowered = text.lower()
        if profile == "auto":
            profile = "female" if any(
                phrase in lowered
                for phrase in ("namaste", "kripya", "dhanyavaad", "please", "thank you")
            ) else "male"

        if profile == "male":
            pool = self._male_voice_samples or self._female_voice_samples
        else:
            pool = self._female_voice_samples or self._male_voice_samples
        if not pool:
            return None
        return random.choice(pool)

    def _collect_voice_samples(self, directory: str) -> list[Path]:
        path = Path(directory)
        if not path.exists():
            self._logger.warning("Voice dataset directory not found: %s", directory)
            return []
        files: list[Path] = []
        for suffix in ("*.wav", "*.mp3", "*.m4a", "*.ogg"):
            files.extend(path.glob(f"**/{suffix}"))
        files = [p for p in files if p.is_file()]
        return sorted(files)

    @staticmethod
    def _mime_type_for_path(path: str) -> str:
        suffix = Path(path).suffix.lower()
        if suffix == ".wav":
            return "audio/wav"
        if suffix == ".mp3":
            return "audio/mpeg"
        if suffix == ".m4a":
            return "audio/mp4"
        if suffix == ".ogg":
            return "audio/ogg"
        return "audio/*"

    @staticmethod
    def _quote_for_android_shell(value: str) -> str:
        return "'" + value.replace("'", "'\"'\"'") + "'"

    @staticmethod
    def _estimate_duration_sec(text: str) -> float:
        words = max(1, len(text.split()))
        return max(2.0, words / 2.1)


class GSMCallGateway:
    YES_WORDS = {"haan", "haanji", "yes", "continue", "aur", "ji"}
    NO_WORDS = {"nahi", "nahin", "no", "band", "khatam", "bye", "bas"}
    END_INTENT_WORDS = {"bye", "goodbye", "nahi", "nahin", "band", "khatam", "stop"}
    MENU_OPTION_TO_INTENT = {
        "1": "weather",
        "2": "market",
        "3": "crop",
        "4": "disease",
        "5": "soil",
        "6": "yield",
        "7": "task",
        "8": "auto",
    }
    MENU_INTENT_KEYWORDS = {
        "weather": {"1", "one", "ek", "mausam", "weather", "barish", "rain"},
        "market": {"2", "two", "do", "mandi", "bhav", "rate", "market"},
        "crop": {"3", "three", "teen", "crop", "fasal", "beej", "sowing"},
        "disease": {"4", "four", "char", "rog", "disease", "keet", "pest"},
        "soil": {"5", "five", "panch", "soil", "mitti", "ph", "npk"},
        "yield": {"6", "six", "chhe", "paidavar", "yield", "utpadan"},
        "task": {"7", "seven", "saat", "task", "schedule", "plan", "kaam"},
        "auto": {"8", "eight", "aath", "auto", "automatic", "free", "seedha"},
    }
    MENU_INTENT_LABELS = {
        "weather": "weather and rainfall",
        "market": "market rates",
        "crop": "crop recommendation",
        "disease": "disease and pest help",
        "soil": "soil advisory",
        "yield": "yield estimate",
        "task": "farm task schedule",
    }

    def __init__(self, config: GatewayConfig) -> None:
        self.config = config
        logging.basicConfig(
            level=getattr(logging, config.log_level, logging.INFO),
            format="%(asctime)s %(levelname)s %(message)s",
        )
        self.logger = logging.getLogger("gsm-gateway")

        self.adb = ADBClient(config, self.logger)
        self.monitor = CallMonitor(self.adb, self.logger, config)
        self.stt = SpeechToTextEngine(config, self.logger)
        self.backend = BackendClient(config, self.logger)
        self.tts_player = PhoneTTSPlayer(config, self.adb, self.logger)
        if config.prewarm_prompt_audio:
            self.tts_player.prewarm(
                [
                    config.greeting_text,
                    config.repeat_prompt_text,
                    config.continue_prompt_text,
                    config.no_input_hangup_text,
                    config.goodbye_text,
                    config.fallback_error_text,
                ]
            )

        self._call_lock = threading.Lock()
        self._conversation_dir = Path(config.conversation_log_dir or "call_logs")
        self._active_call_id: Optional[str] = None
        self._active_call_log_path: Optional[Path] = None
        if self.config.persist_conversation_logs:
            self._conversation_dir.mkdir(parents=True, exist_ok=True)

    def _start_call_trace(self, caller_number: Optional[str]) -> None:
        if not self.config.persist_conversation_logs:
            self._active_call_id = None
            self._active_call_log_path = None
            return
        timestamp = time.strftime("%Y%m%d_%H%M%S", time.localtime())
        caller = re.sub(r"[^0-9+]+", "", (caller_number or "unknown")) or "unknown"
        call_id = f"{timestamp}_{caller}"
        self._active_call_id = call_id
        self._active_call_log_path = self._conversation_dir / f"{call_id}.jsonl"
        self._trace_event("call_start", caller_number=caller_number or "")

    def _trace_event(self, event: str, **fields: object) -> None:
        if not self.config.persist_conversation_logs:
            return
        path = self._active_call_log_path
        if path is None:
            return
        payload = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime()),
            "event": event,
            "call_id": self._active_call_id or "",
        }
        payload.update(fields)
        try:
            with path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(payload, ensure_ascii=False) + "\n")
        except Exception as exc:
            self.logger.debug("Conversation trace write failed: %s", exc)

    def _finish_call_trace(self) -> None:
        self._active_call_id = None
        self._active_call_log_path = None

    def run_forever(self) -> None:
        self.logger.info("AI GSM Gateway starting...")
        reconnect_sleep = max(1.0, self.config.reconnect_sleep_sec)
        while True:
            try:
                self.adb.discover_and_select_device()
                self.monitor.start()
                self.logger.info("Gateway online. Waiting for incoming calls...")
                reconnect_sleep = max(1.0, self.config.reconnect_sleep_sec)
                self._event_loop()
            except KeyboardInterrupt:
                self.logger.info("Shutdown requested.")
                self.monitor.stop()
                return
            except Exception as exc:
                self.logger.error("Gateway error: %s", exc)
                self.monitor.stop()
                time.sleep(reconnect_sleep)
                reconnect_sleep = min(reconnect_sleep * 1.6, self.config.reconnect_max_sleep_sec)

    def _event_loop(self) -> None:
        last_health_check = 0.0
        logcat_degraded = False
        while True:
            try:
                event = self.monitor.events.get(timeout=1.0)
            except queue.Empty:
                # Idle wait: no call state transition in this second.
                now = time.time()
                if now - last_health_check >= max(1.0, self.config.device_health_check_sec):
                    last_health_check = now
                    self.adb.discover_and_select_device()
                    if not self.monitor.is_stream_alive():
                        if self.monitor.is_polling_alive():
                            if not logcat_degraded:
                                self.logger.warning(
                                    "Logcat stream is unavailable; running in polling-only call detection mode."
                                )
                                logcat_degraded = True
                        else:
                            raise RuntimeError(
                                "Call monitor stream and polling both stopped (possible USB disconnect)."
                            )
                    elif logcat_degraded:
                        self.logger.info("Logcat stream recovered.")
                        logcat_degraded = False
                continue
            if event.state == "RINGING":
                self._handle_incoming_call(event)

    def _handle_incoming_call(self, event: CallEvent) -> None:
        if not self._call_lock.acquire(blocking=False):
            self.logger.info("Call already being processed. Ignoring new RINGING event.")
            return

        caller = event.caller_number
        self.logger.info("Incoming call detected from: %s", caller or "unknown")
        self._start_call_trace(caller)
        self._trace_event("incoming_call", caller_number=caller or "")
        should_hangup = True
        try:
            time.sleep(self.config.answer_delay_sec)
            self.adb.answer_call()
            self._trace_event("auto_answer_sent")

            if not self._wait_until_offhook(self.config.offhook_wait_sec):
                self.logger.warning("Call never moved to OFFHOOK state after auto-answer.")
                self._trace_event("offhook_not_confirmed")
                return
            self._trace_event("offhook_confirmed")
            if self.config.force_speakerphone:
                self.adb.try_enable_speakerphone()
            self.adb.boost_incall_volume(self.config.call_volume_keypress_count)

            self._conversation_loop(caller)
        except Exception as exc:
            should_hangup = False
            self.logger.error("Call session error; keeping call open to avoid forced disconnect: %s", exc)
            self._trace_event("call_session_error", error=str(exc))
        finally:
            if should_hangup:
                try:
                    current_state = self.monitor.read_current_state()
                    self._trace_event("session_complete", current_state=current_state)
                    if current_state != "IDLE" and self.config.auto_end_call_on_session_complete:
                        self.adb.end_call()
                    elif current_state != "IDLE":
                        self.logger.info(
                            "Session complete; waiting for caller to end call (timeout=%.0fs).",
                            self.config.call_session_idle_wait_sec,
                        )
                        self._wait_until_idle(self.config.call_session_idle_wait_sec)
                except Exception as exc:
                    self.logger.warning("Failed to end call cleanly: %s", exc)
                    self._trace_event("call_end_error", error=str(exc))
            self._trace_event("call_end")
            self._finish_call_trace()
            self._call_lock.release()

    def _wait_until_offhook(self, timeout_sec: float) -> bool:
        deadline = time.time() + timeout_sec
        saw_active_state = False
        while time.time() < deadline:
            current_state = self.monitor.read_current_state()
            if current_state == "OFFHOOK":
                return True
            if current_state in {"RINGING", "OFFHOOK"}:
                saw_active_state = True
            if current_state == "IDLE":
                return False
            time.sleep(0.2)
        if saw_active_state and self.monitor.read_current_state() != "IDLE":
            # Some devices fail to report OFFHOOK reliably over dumpsys/logcat.
            self.logger.warning(
                "OFFHOOK not confirmed in %.1fs; continuing with active-call fallback.",
                timeout_sec,
            )
            return True
        return False

    def _wait_until_idle(self, timeout_sec: float) -> bool:
        if timeout_sec <= 0:
            return self.monitor.read_current_state() == "IDLE"
        deadline = time.time() + timeout_sec
        while time.time() < deadline:
            if self.monitor.read_current_state() == "IDLE":
                return True
            time.sleep(0.5)
        self.logger.warning("Call did not end within %.0fs wait window.", timeout_sec)
        return False

    def _is_guided_mode(self) -> bool:
        return self.config.call_flow_mode in {"guided", "hybrid", "menu"}

    def _parse_menu_intent(self, text: str) -> Optional[str]:
        normalized = self._normalize(text)
        if not normalized:
            return None
        tokens = set(normalized.split())
        for intent, keywords in self.MENU_INTENT_KEYWORDS.items():
            if tokens & keywords:
                return intent
        for digit in self.MENU_OPTION_TO_INTENT:
            if digit in normalized:
                return self.MENU_OPTION_TO_INTENT[digit]
        return None

    def _run_guided_menu(self) -> Optional[str]:
        if self.monitor.read_current_state() == "IDLE":
            return None
        if not self.tts_player.speak(self.config.guided_menu_prompt_text):
            self.logger.warning("Guided-menu prompt playback failed.")
            self._trace_event("guided_menu_prompt_failed")
            return None
        self._trace_event("guided_menu_prompt_played")

        for _ in range(2):
            selection_input = self.stt.listen_once()
            if self.monitor.read_current_state() == "IDLE":
                return None
            if not selection_input:
                self._trace_event("guided_menu_no_input")
                if not self.tts_player.speak(self.config.guided_menu_invalid_text):
                    self.logger.warning("Guided-menu invalid prompt playback failed.")
                continue
            self._trace_event("guided_menu_input", input_text=selection_input)
            intent = self._parse_menu_intent(selection_input)
            if not intent:
                self._trace_event("guided_menu_unrecognized", input_text=selection_input)
                if not self.tts_player.speak(self.config.guided_menu_invalid_text):
                    self.logger.warning("Guided-menu invalid prompt playback failed.")
                continue
            if intent == "auto":
                self.logger.info("Guided menu selected: auto mode")
                self._trace_event("guided_menu_selected", intent="auto")
                self.tts_player.speak(self.config.guided_menu_auto_ack_text)
                return None
            label = self.MENU_INTENT_LABELS.get(intent, "selected topic")
            self.logger.info("Guided menu selected intent: %s", intent)
            self._trace_event("guided_menu_selected", intent=intent, label=label)
            self.tts_player.speak(f"{self.config.guided_menu_selected_text} {label}.")
            return intent

        self.logger.info("Guided menu unresolved; continuing in auto mode.")
        self._trace_event("guided_menu_unresolved")
        return None

    def _conversation_loop(self, caller_number: Optional[str]) -> None:
        if self.monitor.read_current_state() == "IDLE":
            self.logger.info("Call became IDLE before greeting.")
            return
        session_language = _normalize_language_code(self.config.backend_language, default="hi")
        session_language_locked = False
        self.stt.clear_language_lock()
        if not self.config.auto_detect_caller_language:
            self.stt.lock_language(session_language)
            session_language_locked = True

        self.tts_player.set_output_language(session_language)
        greeting_ok = self.tts_player.speak(self.config.greeting_text)
        self._trace_event("tts_greeting", ok=greeting_ok, language=session_language)
        if not greeting_ok:
            self.logger.warning("Greeting playback failed; continuing with STT anyway.")

        active_intent_hint: Optional[str] = None
        if self._is_guided_mode():
            active_intent_hint = self._run_guided_menu()

        turns = 0
        no_input_count = 0
        unlimited_turns = self.config.max_turns <= 0
        while unlimited_turns or turns < self.config.max_turns:
            if self.monitor.read_current_state() == "IDLE":
                self.logger.info("Caller hung up.")
                self._trace_event("caller_hung_up")
                break

            query = self.stt.listen_once()
            if self.monitor.read_current_state() == "IDLE":
                self.logger.info("Caller hung up during listen.")
                self._trace_event("caller_hung_up_during_listen")
                break
            if not query:
                no_input_count += 1
                self._trace_event("no_input", retry_count=no_input_count)
                if no_input_count > self.config.max_no_input_retries:
                    if self.config.auto_end_call_on_no_input:
                        if self.monitor.read_current_state() == "IDLE":
                            self.logger.info("Caller hung up before no-input prompt.")
                            self._trace_event("caller_hung_up_before_no_input_prompt")
                            break
                        no_input_hangup_ok = self.tts_player.speak(self.config.no_input_hangup_text)
                        self._trace_event("tts_no_input_hangup", ok=no_input_hangup_ok)
                        if not no_input_hangup_ok:
                            self.logger.warning("No-input hangup prompt failed.")
                        break
                    self.logger.info(
                        "No-input retry limit reached; keeping call active and continuing to listen."
                    )
                    no_input_count = 0
                if self.monitor.read_current_state() == "IDLE":
                    self.logger.info("Caller hung up before repeat prompt.")
                    self._trace_event("caller_hung_up_before_repeat_prompt")
                    break
                repeat_ok = self.tts_player.speak(self.config.repeat_prompt_text)
                self._trace_event("tts_repeat_prompt", ok=repeat_ok)
                if not repeat_ok:
                    self.logger.warning("Repeat prompt playback failed.")
                continue

            query = query.strip()
            self.logger.info("Farmer query: %s", query)
            self._trace_event(
                "farmer_query",
                text=query,
                detected_language=self.stt.last_detected_language or "",
                voice_profile=self.stt.last_voice_profile or "",
            )
            if self._is_guided_mode():
                menu_intent = self._parse_menu_intent(query)
                if menu_intent == "auto":
                    active_intent_hint = None
                    if self.monitor.read_current_state() == "IDLE":
                        break
                    self._trace_event("guided_mode_switched_to_auto")
                    self.tts_player.speak(self.config.guided_menu_auto_ack_text)
                    continue
                if menu_intent and menu_intent in self.MENU_INTENT_LABELS:
                    active_intent_hint = menu_intent
                    if self.monitor.read_current_state() == "IDLE":
                        break
                    label = self.MENU_INTENT_LABELS.get(menu_intent, "selected topic")
                    self._trace_event("intent_hint_updated", intent=menu_intent, label=label)
                    self.tts_player.speak(f"{self.config.guided_menu_selected_text} {label}.")
                    continue

            detected_language = self.stt.last_detected_language or _normalize_language_code(
                self.config.backend_language,
                default="hi",
            )
            if self.config.auto_detect_caller_language:
                if self.config.lock_language_per_call:
                    if not session_language_locked and self._is_language_lock_candidate(query):
                        session_language = _normalize_language_code(detected_language, default="hi")
                        self.stt.lock_language(session_language)
                        session_language_locked = True
                        self.logger.info("Call language locked to: %s", session_language)
                else:
                    session_language = _normalize_language_code(detected_language, default="hi")
            self.tts_player.set_output_language(session_language)
            if self.stt.last_voice_profile != "unknown":
                self.logger.info("Detected caller voice profile: %s", self.stt.last_voice_profile)

            if self._looks_like_end_intent(query):
                if self.monitor.read_current_state() == "IDLE":
                    self.logger.info("Caller hung up before goodbye prompt.")
                    self._trace_event("caller_hung_up_before_goodbye")
                    break
                goodbye_ok = self.tts_player.speak(self.config.goodbye_text)
                self._trace_event("tts_goodbye", ok=goodbye_ok, reason="end_intent")
                if not goodbye_ok:
                    self.logger.warning("Goodbye playback failed.")
                break

            no_input_count = 0
            turns += 1
            ask_started = time.time()
            ai_reply = self.backend.ask(
                query,
                caller_number,
                language_code=session_language,
                voice_profile=self.stt.last_voice_profile,
                intent_hint=active_intent_hint,
            )
            self._trace_event(
                "ai_response",
                text=ai_reply,
                elapsed_sec=round(time.time() - ask_started, 2),
                language=session_language,
                intent_hint=active_intent_hint or "",
            )
            self.logger.info("AI response: %s", ai_reply)
            if self.monitor.read_current_state() == "IDLE":
                self.logger.info("Caller hung up before AI response playback.")
                self._trace_event("caller_hung_up_before_ai_playback")
                break
            ai_tts_ok = self.tts_player.speak(ai_reply)
            self._trace_event("tts_ai_response", ok=ai_tts_ok)
            if not ai_tts_ok:
                self.logger.warning("AI response playback failed; continuing conversation.")

            if not unlimited_turns and turns >= self.config.max_turns:
                if self.monitor.read_current_state() == "IDLE":
                    self.logger.info("Caller hung up before final goodbye.")
                    self._trace_event("caller_hung_up_before_final_goodbye")
                    break
                final_goodbye_ok = self.tts_player.speak(self.config.goodbye_text)
                self._trace_event("tts_goodbye", ok=final_goodbye_ok, reason="max_turns_reached")
                if not final_goodbye_ok:
                    self.logger.warning("Goodbye playback failed.")
                break

            if not self.config.ask_continue_prompt_each_turn:
                continue

            if self.monitor.read_current_state() == "IDLE":
                self.logger.info("Caller hung up before continue prompt.")
                self._trace_event("caller_hung_up_before_continue_prompt")
                break
            continue_prompt_ok = self.tts_player.speak(self.config.continue_prompt_text)
            self._trace_event("tts_continue_prompt", ok=continue_prompt_ok)
            if not continue_prompt_ok:
                self.logger.warning("Continue prompt playback failed.")
            follow_up = self.stt.listen_once()
            if self.monitor.read_current_state() == "IDLE":
                self.logger.info("Caller hung up during follow-up listen.")
                self._trace_event("caller_hung_up_during_followup")
                break
            if follow_up and self._looks_like_no(follow_up):
                if self.monitor.read_current_state() == "IDLE":
                    self.logger.info("Caller hung up before goodbye.")
                    self._trace_event("caller_hung_up_before_goodbye_after_followup")
                    break
                followup_goodbye_ok = self.tts_player.speak(self.config.goodbye_text)
                self._trace_event("tts_goodbye", ok=followup_goodbye_ok, reason="followup_no")
                if not followup_goodbye_ok:
                    self.logger.warning("Goodbye playback failed.")
                break

    def _looks_like_no(self, text: str) -> bool:
        normalized = self._normalize(text)
        tokens = set(normalized.split())
        return bool(tokens & self.NO_WORDS)

    def _looks_like_end_intent(self, text: str) -> bool:
        normalized = self._normalize(text)
        tokens = set(normalized.split())
        return bool(tokens & self.END_INTENT_WORDS)

    @staticmethod
    def _normalize(text: str) -> str:
        text = text.lower()
        text = re.sub(r"[^a-zA-Z0-9\u0900-\u0D7F\s]", " ", text)
        return re.sub(r"\s+", " ", text).strip()

    @staticmethod
    def _is_language_lock_candidate(text: str) -> bool:
        cleaned = re.sub(r"\s+", " ", (text or "").strip())
        if len(cleaned) < 6:
            return False
        if any("\u0900" <= ch <= "\u0D7F" for ch in cleaned):
            return True
        tokens = set(re.findall(r"[a-zA-Z']+", cleaned.lower()))
        if len(tokens) < 3:
            return False
        for hints in TRANSLITERATED_LANGUAGE_HINTS.values():
            if len(tokens & hints) >= 2:
                return True
        if len(tokens & ENGLISH_DETECTION_HINTS) >= 2:
            return True
        return False


def print_boot_checks(config: GatewayConfig) -> None:
    print("============================================================")
    print("AI GSM Call Gateway (USB Android)")
    print("============================================================")
    print(f"ADB Path             : {config.adb_path}")
    print(f"ADB Serial           : {config.adb_serial or '(auto-detect)'}")
    print(f"Backend Query URL    : {config.backend_query_url}")
    print(f"STT Engine           : {config.stt_engine}")
    print(f"STT Language         : {config.stt_language}")
    print(f"Auto Lang Detect     : {config.auto_detect_caller_language}")
    print(f"Lang Lock / Call     : {config.lock_language_per_call}")
    print(f"DTMF Detect          : {config.enable_dtmf_detection}")
    print(f"DTMF A-D Allowed     : {config.dtmf_allow_abcd}")
    print(f"TTS Engine           : {config.tts_engine}")
    print(f"TTS Language         : {config.tts_language}")
    print(f"TTS Rate / Pitch     : {config.phone_tts_rate:.2f} / {config.phone_tts_pitch:.2f}")
    print(f"TTS Stream           : {config.phone_tts_stream}")
    print(f"TTS Speaker Route    : {'forced' if config.phone_tts_force_speaker else 'system default'}")
    print(f"TTS Audio Mode       : {config.phone_tts_audio_mode}")
    print(f"TTS Earpiece Route   : {'enabled' if config.in_call_tts_route_earpiece else 'disabled'}")
    print(f"Voice Profile        : {config.voice_profile}")
    print(f"Voice Output Mode    : {config.voice_output_mode}")
    print(f"Remote Audio Dir     : {config.remote_audio_dir}")
    print(f"Speakerphone Mode    : {'enabled' if config.force_speakerphone else 'disabled'}")
    print(f"Call Flow Mode       : {config.call_flow_mode}")
    print(f"Continue Prompt/Turn : {'enabled' if config.ask_continue_prompt_each_turn else 'disabled'}")
    print(
        "Conversation Logs    : "
        f"{'enabled' if config.persist_conversation_logs else 'disabled'} ({config.conversation_log_dir})"
    )
    max_turns_text = "unlimited" if config.max_turns <= 0 else str(config.max_turns)
    print(f"Max Turns / Call     : {max_turns_text}")
    print("============================================================")


def list_microphone_names() -> list[str]:
    if sr is None:
        return []
    try:
        names = sr.Microphone.list_microphone_names()
        return [str(name) for name in names]
    except Exception:
        return []


def _derive_health_url(query_url: str) -> str:
    parsed = urlparse(query_url)
    return urlunparse((parsed.scheme, parsed.netloc, "/health", "", "", ""))


def run_preflight_checks(config: GatewayConfig) -> bool:
    logger = logging.getLogger("gsm-gateway-precheck")
    ok = True

    print("[CHECK] ADB binary")
    try:
        proc = subprocess.run(
            [config.adb_path, "version"],
            text=True,
            encoding="utf-8",
            errors="ignore",
            capture_output=True,
            check=True,
            timeout=8,
        )
        first_line = (proc.stdout or "").splitlines()
        print(f"  OK: {first_line[0] if first_line else 'adb available'}")
    except Exception as exc:
        print(f"  FAIL: adb not usable ({exc})")
        ok = False

    adb = ADBClient(config, logger)
    print("[CHECK] USB Android device")
    try:
        serial = adb.discover_and_select_device()
        print(f"  OK: selected device serial {serial}")
    except Exception as exc:
        print(f"  FAIL: {exc}")
        ok = False

    if ok and config.voice_output_mode == "android_tts_broadcast":
        print("[CHECK] Android TTS bridge package")
        try:
            proc = adb.shell("pm list packages", timeout=8.0, check=False)
            packages = proc.stdout or ""
            if f"package:{config.phone_tts_bridge_package}" in packages:
                print(f"  OK: bridge package installed ({config.phone_tts_bridge_package})")
            else:
                print(f"  FAIL: bridge package missing ({config.phone_tts_bridge_package})")
                ok = False
        except Exception as exc:
            print(f"  FAIL: could not verify bridge package ({exc})")
            ok = False

    print("[CHECK] STT dependencies and microphone")
    if sr is None:
        print("  FAIL: SpeechRecognition is not installed.")
        ok = False
    else:
        mic_names = list_microphone_names()
        if not mic_names:
            print("  FAIL: no microphone devices found by PyAudio.")
            ok = False
        else:
            print(f"  OK: detected {len(mic_names)} microphone device(s).")
            selected = config.mic_device_index if config.mic_device_index is not None else 0
            if selected >= len(mic_names):
                print(f"  WARN: MIC_DEVICE_INDEX={selected} is out of range (0..{len(mic_names)-1}).")

    print("[CHECK] Backend health")
    health_url = _derive_health_url(config.backend_query_url)
    try:
        response = requests.get(health_url, timeout=min(8.0, config.backend_timeout_sec))
        if response.ok:
            print(f"  OK: backend health reachable ({health_url})")
        else:
            print(f"  FAIL: backend health returned HTTP {response.status_code} ({health_url})")
            ok = False
    except Exception as exc:
        print(f"  FAIL: backend not reachable ({exc})")
        ok = False

    run_gtts_check = config.tts_engine not in {"coqui_xtts", "coqui"}
    if config.tts_engine in {"coqui_xtts", "coqui"}:
        print("[CHECK] Dataset voice synthesis (Coqui XTTS)")
        if CoquiTTS is None:
            print("  WARN: Coqui TTS package not installed. Falling back to gTTS precheck.")
            run_gtts_check = True
        else:
            female_dir = Path(config.female_voice_dataset_dir)
            male_dir = Path(config.male_voice_dataset_dir)
            female_count = (
                len([p for p in female_dir.glob("**/*") if p.suffix.lower() in {".wav", ".mp3", ".m4a", ".ogg"}])
                if female_dir.exists()
                else 0
            )
            male_count = (
                len([p for p in male_dir.glob("**/*") if p.suffix.lower() in {".wav", ".mp3", ".m4a", ".ogg"}])
                if male_dir.exists()
                else 0
            )
            if female_count == 0 and male_count == 0:
                print("  WARN: no reference voices found. Falling back to gTTS precheck.")
                run_gtts_check = True
            else:
                print(f"  OK: reference voices detected (female={female_count}, male={male_count})")
    if run_gtts_check:
        print("[CHECK] gTTS synthesis")
        tmp_file = None
        try:
            Path(config.temp_audio_dir).mkdir(parents=True, exist_ok=True)
            tmp_file = os.path.join(config.temp_audio_dir, f"precheck_{int(time.time())}.mp3")
            gTTS(text="namaste", lang=config.tts_language).save(tmp_file)
            print("  OK: local TTS file generation succeeded")
        except Exception as exc:
            print(f"  FAIL: gTTS failed ({exc})")
            ok = False
        finally:
            if tmp_file:
                try:
                    os.remove(tmp_file)
                except OSError:
                    pass

    print("[CHECK] Summary")
    print(f"  {'READY' if ok else 'NOT READY'} for live USB GSM call handling")
    return ok

def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="AI GSM Call Gateway")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Run preflight checks (ADB, USB phone, STT/TTS, backend) and exit.",
    )
    parser.add_argument(
        "--list-mics",
        action="store_true",
        help="List microphone device indices and names, then exit.",
    )
    return parser


def main() -> int:
    args = build_arg_parser().parse_args()
    config = GatewayConfig()
    print_boot_checks(config)

    if args.list_mics:
        mic_names = list_microphone_names()
        if not mic_names:
            print("No microphone devices detected.")
            return 1
        print("Microphone devices:")
        for idx, name in enumerate(mic_names):
            print(f"  [{idx}] {name}")
        if not args.check:
            return 0

    if args.check:
        return 0 if run_preflight_checks(config) else 1

    try:
        gateway = GSMCallGateway(config)
        gateway.run_forever()
    except KeyboardInterrupt:
        return 0
    except Exception as exc:
        logging.basicConfig(level=logging.ERROR)
        logging.error("Gateway failed to start: %s", exc)
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

