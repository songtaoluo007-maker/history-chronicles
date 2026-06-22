/** 时代 */
export interface Era {
  id: string
  name: string
  subtitle: string
  period: string
  description: string
  themeColor: string
  accentColor: string
  bgMusic: string
  isFree: boolean
  price: number
  order: number
}

/** 场景 */
export interface Scene {
  id: string
  eraId: string
  name: string
  subtitle: string
  description: string
  order: number
  narrative: Narrative
  hotspots: Hotspot[]
}

/** 热区 */
export interface Hotspot {
  id: string
  sceneId: string
  type: 'npc' | 'artifact' | 'event'
  x: number
  y: number
  width: number
  height: number
  targetId: string | null
  icon: string
  pulseColor: string
  label: string
}

/** NPC */
export interface Npc {
  id: string
  name: string
  title: string
  eraId: string
  personality: string
  speechStyle: string
  greeting: string
  layers: {
    surface: string[]
    middle: string[]
    deep: string[]
    monologue: string
  }
  knowledge: string[]
}

/** 信物 */
export interface Artifact {
  id: string
  name: string
  eraId: string
  sceneId: string
  rarity: 'common' | 'rare' | 'legendary'
  description: string
  historicalContext: string
  relationToEvent: string
  image: string
  collected?: boolean
}

/** 事件叙事 */
export interface Narrative {
  cause: string
  process: string
  climax: string
  ending: string
  keyFigures?: string[]
  timePeriod?: string
  significance?: string
}

/** 游戏进度 */
export interface GameProgress {
  currentEra: string
  currentScene: string
  collectedArtifacts: string[]
  visitedScenes: string[]
  npcLayers: Record<string, string>
}

/** 对话请求 */
export interface DialogueRequest {
  npcId: string
  message: string
  layer?: string
}

/** 对话响应 */
export interface DialogueResponse {
  response: string
  npc: string
  layer: string
}
