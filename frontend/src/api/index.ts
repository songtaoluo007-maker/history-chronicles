import type { Era, Scene, Npc, Artifact, DialogueRequest, DialogueResponse } from '../types/game'

const BASE = 'http://localhost:8001/api'

async function fetchJSON<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  })
  if (!res.ok) throw new Error(`API Error: ${res.status}`)
  return res.json()
}

/** 获取所有时代 */
export async function getEras(): Promise<Era[]> {
  const data = await fetchJSON<{ eras: Era[] }>('/eras')
  return data.eras
}

/** 获取时代下的场景 */
export async function getEraScenes(eraId: string): Promise<Scene[]> {
  const data = await fetchJSON<{ scenes: Scene[] }>(`/eras/${eraId}/scenes`)
  return data.scenes
}

/** 获取场景详情（含热区） */
export async function getScene(sceneId: string): Promise<Scene> {
  return fetchJSON<Scene>(`/scenes/${sceneId}`)
}

/** 获取NPC详情 */
export async function getNpc(npcId: string): Promise<Npc> {
  return fetchJSON<Npc>(`/npcs/${npcId}`)
}

/** 发起对话 */
export async function sendDialogue(req: DialogueRequest): Promise<DialogueResponse> {
  return fetchJSON<DialogueResponse>('/dialogue', {
    method: 'POST',
    body: JSON.stringify({ npc_id: req.npcId, message: req.message, layer: req.layer || 'surface' })
  })
}

/** 获取所有信物 */
export async function getArtifacts(): Promise<Artifact[]> {
  const data = await fetchJSON<{ artifacts: Artifact[] }>('/artifacts')
  return data.artifacts
}

/** 收集信物 */
export async function collectArtifact(artifactId: string): Promise<{ success: boolean; artifact: Artifact }> {
  return fetchJSON('/artifacts/collect', {
    method: 'POST',
    body: JSON.stringify({ artifact_id: artifactId })
  })
}
