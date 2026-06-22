"""
《史鉴》后端 API
FastAPI + DeepSeek AI 对话
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import json
import os
import httpx
from typing import Optional

app = FastAPI(title="史鉴 API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据目录
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def load_json(filename: str) -> list | dict:
    path = os.path.join(DATA_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ============ 模型 ============

class DialogueRequest(BaseModel):
    npc_id: str
    message: str
    layer: str = "surface"  # surface / middle / deep / monologue


class CollectRequest(BaseModel):
    artifact_id: str


class ProgressData(BaseModel):
    current_era: str
    current_scene: str
    collected_artifacts: list[str]
    visited_scenes: list[str]
    npc_layers: dict[str, str]  # npc_id -> current_layer


# ============ 时代 API ============

@app.get("/api/eras")
async def get_eras():
    eras = load_json("eras.json")
    return {"eras": eras}


@app.get("/api/eras/{era_id}")
async def get_era(era_id: str):
    eras = load_json("eras.json")
    era = next((e for e in eras if e["id"] == era_id), None)
    if not era:
        raise HTTPException(404, "时代不存在")
    return era


# ============ 场景 API ============

@app.get("/api/scenes/{scene_id}")
async def get_scene(scene_id: str):
    # 从所有时代的场景文件中查找
    scenes = load_json("scenes_xsz.json")
    scene = next((s for s in scenes if s["id"] == scene_id), None)
    if not scene:
        raise HTTPException(404, "场景不存在")

    # 加载热区
    hotspots_data = load_json("hotspots.json")
    scene["hotspots"] = hotspots_data.get(scene_id, [])

    return scene


@app.get("/api/eras/{era_id}/scenes")
async def get_era_scenes(era_id: str):
    scenes = load_json("scenes_xsz.json")
    return {"scenes": [s for s in scenes if s["eraId"] == era_id]}


# ============ NPC API ============

@app.get("/api/npcs/{npc_id}")
async def get_npc(npc_id: str):
    npcs = load_json("npcs_xsz.json")
    npc = next((n for n in npcs if n["id"] == npc_id), None)
    if not npc:
        raise HTTPException(404, "NPC不存在")
    return npc


@app.post("/api/dialogue")
async def dialogue(req: DialogueRequest):
    npcs = load_json("npcs_xsz.json")
    npc = next((n for n in npcs if n["id"] == req.npc_id), None)
    if not npc:
        raise HTTPException(404, "NPC不存在")

    # 构建对话上下文
    system_prompt = f"""你是历史人物{npc['name']}，{npc['title']}。
性格：{npc['personality']}
说话风格：{npc['speechStyle']}

你正在与一位来自后世的访客对话。请以第一人称回答，保持历史准确性，同时展现人物性格。

当前对话层级：{req.layer}
- surface：表层对话，介绍基本情况
- middle：中层对话，分享个人经历和感受
- deep：深层对话，历史评价和哲学思考
- monologue：独白，内心独白，最真实的情感

请用中文回答，字数控制在100-200字。"""

    # 获取该层级的预设回复
    layer_responses = npc.get("layers", {}).get(req.layer, [])
    if not layer_responses:
        layer_responses = npc.get("layers", {}).get("surface", [])

    # 使用预设回复（MVP阶段先用预设，后续接入AI）
    if layer_responses:
        response = layer_responses[0] if layer_responses else f"我是{npc['name']}，很高兴见到你。"
    else:
        response = f"我是{npc['name']}，{npc['title']}。{npc['greeting']}"

    return {"response": response, "npc": npc["name"], "layer": req.layer}


# ============ 信物 API ============

@app.get("/api/artifacts")
async def get_artifacts():
    artifacts = load_json("artifacts_xsz.json")
    return {"artifacts": artifacts}


@app.post("/api/artifacts/collect")
async def collect_artifact(req: CollectRequest):
    artifacts = load_json("artifacts_xsz.json")
    artifact = next((a for a in artifacts if a["id"] == req.artifact_id), None)
    if not artifact:
        raise HTTPException(404, "信物不存在")
    return {"success": True, "artifact": artifact}


# ============ 进度 API ============

@app.get("/api/progress")
async def get_progress():
    # MVP阶段返回默认进度
    return {
        "current_era": "xia_shang_zhou",
        "current_scene": "dayu_flood",
        "collected_artifacts": [],
        "visited_scenes": [],
        "npc_layers": {}
    }


# ============ 健康检查 ============

@app.get("/api/health")
async def health():
    return {"status": "ok", "name": "史鉴 API", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
