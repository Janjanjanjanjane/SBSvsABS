"""방청 녹취 정리기 서버

- index.html 을 보여주고
- 1단계: 음성 파일을 받아 NAVER CLOVA Speech(장문 인식)로 받아쓰기 (화자 구분 + 소리 이벤트)
- 2단계: Claude API 호출을 대신 전달 (API 키를 브라우저에 노출하지 않기 위해)

실행:  pip install -r requirements.txt  →  python server.py  →  http://localhost:8000
키 설정: .env.example 을 복사해 .env 로 만들고 값 채우기 (.env 는 절대 커밋하지 말 것)
"""
import json
import os
import tempfile
import threading
import time
import uuid
from pathlib import Path

import requests
from flask import Flask, Response, jsonify, request, send_from_directory

ROOT = Path(__file__).parent


def load_env():
    p = ROOT / ".env"
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env()
CLOVA_URL = os.environ.get("CLOVA_INVOKE_URL", "").rstrip("/")
CLOVA_KEY = os.environ.get("CLOVA_SECRET_KEY", "")
CLAUDE_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
ACCESS_CODE = os.environ.get("ACCESS_CODE", "")  # 인터넷에 배포할 때 아무나 키를 쓰지 못하게 하는 접속 코드
ALLOW_ORIGIN = os.environ.get("ALLOW_ORIGIN", "*")  # GitHub Pages 주소만 허용하려면 https://아이디.github.io

app = Flask(__name__)
JOBS = {}


@app.after_request
def cors(r):
    r.headers["Access-Control-Allow-Origin"] = ALLOW_ORIGIN
    r.headers["Access-Control-Allow-Headers"] = "Content-Type, X-Access-Code"
    r.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return r


def denied():
    if request.method == "OPTIONS":
        return ("", 204)
    if ACCESS_CODE and request.headers.get("X-Access-Code", "") != ACCESS_CODE:
        return jsonify(error="접속 코드가 맞지 않습니다."), 401
    return None


@app.route("/")
def index():
    return send_from_directory(ROOT, "index.html")


@app.get("/api/health")
def health():
    return jsonify(clova=bool(CLOVA_URL and CLOVA_KEY), claude=bool(CLAUDE_KEY), code=bool(ACCESS_CODE))


# ---------------- 1단계: CLOVA Speech ----------------
def _json(r):
    try:
        return r.json()
    except Exception:
        return {"message": r.text[:300]}


def _slim(d):
    segs = []
    for s in d.get("segments") or []:
        sp = s.get("speaker") or {}
        label = sp.get("name") or sp.get("label") or (s.get("diarization") or {}).get("label") or "?"
        segs.append({"start": s.get("start", 0) / 1000, "end": s.get("end", 0) / 1000,
                     "text": (s.get("textEdited") or s.get("text") or "").strip(),
                     "speaker": f"참석자 {label}", "conf": s.get("confidence")})
    events = [{"type": e.get("type"), "label": e.get("label"),
               "start": (e.get("start") or 0) / 1000, "end": (e.get("end") or 0) / 1000}
              for e in d.get("events") or []]
    return {"segments": [s for s in segs if s["text"]], "events": events}


def _work(jid, path, name, params):
    J = JOBS[jid]
    H = {"X-CLOVASPEECH-API-KEY": CLOVA_KEY}

    def post(p):
        with open(path, "rb") as fh:
            return requests.post(f"{CLOVA_URL}/recognizer/upload", headers=H, timeout=4 * 3600, files={
                "media": (name, fh, "application/octet-stream"),
                "params": (None, json.dumps(p, ensure_ascii=False), "application/json")})

    try:
        # ① 비동기로 맡기고 토큰으로 진행 상황 확인
        try:
            J["message"] = "클로바에 올리는 중"
            r = post(params)
            d = _json(r)
            token = d.get("token")
            if not (r.ok and token):
                raise RuntimeError(d.get("message") or f"HTTP {r.status_code}")
            J["message"] = "클로바가 받아쓰는 중"
            while True:
                time.sleep(5)
                s = requests.get(f"{CLOVA_URL}/recognizer/{token}", headers=H, timeout=60)
                sd = _json(s)
                res = sd.get("result", "")
                if res == "COMPLETED":
                    J.update(status="done", progress=100, message="완료", result=_slim(sd))
                    return
                if res in ("FAILED", "TIMEOUT") or res.startswith("ERROR"):
                    raise RuntimeError(sd.get("message") or res)
                if isinstance(sd.get("progress"), (int, float)):
                    J["progress"] = sd["progress"]
        except Exception as e:  # ② 비동기가 안 되면 동기 방식으로 한 번 더
            J["message"] = f"다른 방식으로 다시 받아쓰는 중 (몇 분 걸릴 수 있음) — {e}"
            r = post({**params, "completion": "sync"})
            d = _json(r)
            if r.ok and d.get("result") == "COMPLETED":
                J.update(status="done", progress=100, message="완료", result=_slim(d))
                return
            raise RuntimeError(d.get("message") or f"HTTP {r.status_code}")
    except Exception as e:
        J.update(status="error", message=f"클로바 받아쓰기 실패: {e}")
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


@app.route("/api/stt", methods=["POST", "OPTIONS"])
def stt_start():
    if (d := denied()):
        return d
    if not (CLOVA_URL and CLOVA_KEY):
        return jsonify(error="서버 .env에 CLOVA_INVOKE_URL, CLOVA_SECRET_KEY가 없습니다."), 500
    f = request.files.get("media")
    if not f:
        return jsonify(error="음성 파일이 없습니다."), 400
    words = [w.strip() for w in request.form.get("boost", "").replace("\n", ",").split(",") if w.strip()]
    params = {"language": "ko-KR", "completion": "async", "wordAlignment": False, "fullText": True,
              "noiseFiltering": True, "diarization": {"enable": True}, "sed": {"enable": True}}
    if words:
        params["boostings"] = [{"words": ",".join(words[:500]), "weight": 2}]
    fd, path = tempfile.mkstemp(suffix=Path(f.filename or "a.mp3").suffix)
    os.close(fd)
    f.save(path)
    jid = uuid.uuid4().hex[:12]
    JOBS[jid] = {"status": "running", "progress": 0, "message": "준비 중", "result": None}
    threading.Thread(target=_work, args=(jid, path, f.filename or "audio.mp3", params), daemon=True).start()
    return jsonify(job=jid)


@app.get("/api/stt/<jid>")
def stt_status(jid):
    if (d := denied()):
        return d
    J = JOBS.get(jid)
    if not J:
        return jsonify(status="error", message="작업을 찾을 수 없습니다 (서버가 재시작됐을 수 있음)."), 404
    return jsonify(J)


# ---------------- 2단계: Claude ----------------
@app.route("/api/claude", methods=["POST", "OPTIONS"])
def claude():
    if (d := denied()):
        return d
    if not CLAUDE_KEY:
        return jsonify(error={"message": "서버 .env에 ANTHROPIC_API_KEY가 없습니다."}), 500
    b = request.get_json(force=True)
    r = requests.post("https://api.anthropic.com/v1/messages", timeout=900, headers={
        "x-api-key": CLAUDE_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"},
        json={"model": b.get("model"), "max_tokens": min(int(b.get("max_tokens", 16000)), 32000),
              "system": b.get("system", ""), "messages": [{"role": "user", "content": b.get("user", "")}]})
    return Response(r.content, status=r.status_code, content_type="application/json")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"\n  방청 녹취 정리기 →  http://localhost:{port}\n"
          f"  CLOVA: {'연결됨' if CLOVA_URL and CLOVA_KEY else '키 없음'} · Claude: {'연결됨' if CLAUDE_KEY else '키 없음(페이지에서 입력)'}\n")
    app.run(host="0.0.0.0", port=port, threaded=True)
