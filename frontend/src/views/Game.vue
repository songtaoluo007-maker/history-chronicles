<template>
  <div class="game">
    <!-- 全屏背景场景 -->
    <div class="bg-layer">
      <div class="bg-scene" :style="{ background: sceneGradient }" />
      <div class="bg-vignette" />
    </div>

    <!-- 顶部导航 -->
    <header class="top-bar">
      <button class="back-btn" @click="goBack">← 返回</button>
      <div class="era-info">
        <span class="era-name">{{ currentEra?.name || '' }}</span>
        <span class="scene-name">{{ currentScene?.name || '' }}</span>
      </div>
      <div class="progress-dots">
        <span
          v-for="(s, i) in scenes"
          :key="s.id"
          class="dot"
          :class="{ active: s.id === currentSceneId, visited: visitedScenes.includes(s.id) }"
          @click="switchScene(s.id)"
        />
      </div>
    </header>

    <!-- 热区叠加层 -->
    <div class="hotspot-layer" v-if="currentScene">
      <div
        v-for="hs in currentScene.hotspots"
        :key="hs.id"
        class="hotspot"
        :class="{ collected: collectedArtifacts.includes(hs.targetId || '') }"
        :style="hotspotStyle(hs)"
        @click="onHotspotClick(hs)"
      >
        <span class="hotspot__icon">{{ hs.icon }}</span>
        <span class="hotspot__label">{{ hs.label }}</span>
      </div>
    </div>

    <!-- 叙事面板（左下） -->
    <div class="narrative-float" v-if="showNarrative && currentScene">
      <div class="narrative-phase">{{ narrativePhase }}</div>
      <p class="narrative-text">{{ currentNarrativeText }}</p>
      <div class="narrative-nav">
        <button v-if="narrativeIndex > 0" @click="narrativeIndex--">上一段</button>
        <span>{{ narrativeIndex + 1 }} / 4</span>
        <button v-if="narrativeIndex < 3" @click="narrativeIndex++">下一段</button>
        <button v-else @click="showNarrative = false">收起</button>
      </div>
    </div>

    <!-- NPC对话面板（右侧） -->
    <div class="dialogue-float" :class="{ open: showDialogue }">
      <div class="dialogue-header">
        <span class="npc-name">{{ currentNpc?.name || '' }}</span>
        <span class="npc-title">{{ currentNpc?.title || '' }}</span>
        <button class="close-btn" @click="showDialogue = false">✕</button>
      </div>
      <div class="dialogue-body" ref="dialogueBody">
        <div
          v-for="(msg, i) in dialogueMessages"
          :key="i"
          class="message"
          :class="msg.role"
        >
          <div class="message__text">{{ msg.text }}</div>
        </div>
      </div>
      <div class="dialogue-input">
        <input
          v-model="userInput"
          placeholder="说点什么..."
          @keyup.enter="sendMessage"
        />
        <button @click="sendMessage">发送</button>
      </div>
    </div>

    <!-- 信物收集弹窗 -->
    <div class="artifact-popup" v-if="showArtifactPopup" @click.self="showArtifactPopup = false">
      <div class="artifact-card">
        <div class="artifact-icon">🏺</div>
        <h3>{{ collectedArtifact?.name }}</h3>
        <p class="artifact-desc">{{ collectedArtifact?.description }}</p>
        <p class="artifact-context">{{ collectedArtifact?.historicalContext }}</p>
        <button @click="showArtifactPopup = false">收入图鉴</button>
      </div>
    </div>

    <!-- 底部操作栏 -->
    <div class="bottom-dock">
      <button
        class="dock-btn"
        :class="{ active: showNarrative }"
        @click="showNarrative = !showNarrative"
      >
        📜 叙事
      </button>
      <button
        class="dock-btn"
        v-for="npc in npcs"
        :key="npc.id"
        @click="openDialogue(npc)"
      >
        👤 {{ npc.name }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { Era, Scene, Hotspot, Npc, Artifact } from '../types/game'
import { getEras, getEraScenes, getScene, getNpc, sendDialogue, getArtifacts, collectArtifact } from '../api'

const route = useRoute()
const router = useRouter()

// 状态
const eras = ref<Era[]>([])
const scenes = ref<Scene[]>([])
const currentSceneId = ref<string>('')
const currentScene = ref<Scene | null>(null)
const currentEra = computed(() => eras.value.find(e => e.id === route.params.eraId))
const npcs = ref<Npc[]>([])
const artifacts = ref<Artifact[]>([])

// 进度
const visitedScenes = ref<string[]>([])
const collectedArtifacts = ref<string[]>([])

// 叙事
const showNarrative = ref(false)
const narrativeIndex = ref(0)
const narrativePhases = ['起因', '经过', '高潮', '结局']
const narrativePhase = computed(() => narrativePhases[narrativeIndex.value])
const currentNarrativeText = computed(() => {
  if (!currentScene.value) return ''
  const n = currentScene.value.narrative
  return [n.cause, n.process, n.climax, n.ending][narrativeIndex.value]
})

// 对话
const showDialogue = ref(false)
const currentNpc = ref<Npc | null>(null)
const dialogueMessages = ref<Array<{ role: string; text: string }>>([])
const userInput = ref('')
const dialogueBody = ref<HTMLElement | null>(null)

// 信物弹窗
const showArtifactPopup = ref(false)
const collectedArtifact = ref<Artifact | null>(null)

// 场景渐变背景
const sceneGradient = computed(() => {
  const color = currentEra.value?.themeColor || '#2D5A27'
  return `radial-gradient(ellipse at center, ${color}40, #0a0a0a)`
})

// 热区样式
function hotspotStyle(hs: Hotspot) {
  return {
    left: `${hs.x}%`,
    top: `${hs.y}%`,
    width: `${hs.width}%`,
    height: `${hs.height}%`,
    '--pulse-color': hs.pulseColor
  }
}

// 初始化
onMounted(async () => {
  const eraId = route.params.eraId as string
  try {
    eras.value = await getEras()
    scenes.value = await getEraScenes(eraId)
    if (scenes.value.length > 0) {
      currentSceneId.value = scenes.value[0].id
      await loadScene(scenes.value[0].id)
    }
    artifacts.value = await getArtifacts()
    // 加载NPC
    for (const s of scenes.value) {
      for (const hs of s.hotspots) {
        if (hs.type === 'npc' && hs.targetId) {
          try {
            const npc = await getNpc(hs.targetId)
            if (!npcs.value.find(n => n.id === npc.id)) {
              npcs.value.push(npc)
            }
          } catch {}
        }
      }
    }
  } catch (e) {
    console.error('初始化失败:', e)
  }
})

async function loadScene(sceneId: string) {
  try {
    currentScene.value = await getScene(sceneId)
    if (!visitedScenes.value.includes(sceneId)) {
      visitedScenes.value.push(sceneId)
    }
    narrativeIndex.value = 0
  } catch (e) {
    console.error('加载场景失败:', e)
  }
}

function switchScene(sceneId: string) {
  currentSceneId.value = sceneId
  loadScene(sceneId)
}

function goBack() {
  router.push('/')
}

// 热区点击
function onHotspotClick(hs: Hotspot) {
  if (hs.type === 'npc' && hs.targetId) {
    const npc = npcs.value.find(n => n.id === hs.targetId)
    if (npc) openDialogue(npc)
  } else if (hs.type === 'artifact' && hs.targetId) {
    collectNewArtifact(hs.targetId)
  } else if (hs.type === 'event') {
    showNarrative.value = true
  }
}

// 打开NPC对话
function openDialogue(npc: Npc) {
  currentNpc.value = npc
  showDialogue.value = true
  if (dialogueMessages.value.length === 0) {
    dialogueMessages.value = [{ role: 'npc', text: npc.greeting }]
  }
}

// 发送消息
async function sendMessage() {
  if (!userInput.value.trim() || !currentNpc.value) return
  const msg = userInput.value.trim()
  dialogueMessages.value.push({ role: 'user', text: msg })
  userInput.value = ''

  try {
    const layer = determineLayer()
    const res = await sendDialogue({ npcId: currentNpc.value.id, message: msg, layer })
    dialogueMessages.value.push({ role: 'npc', text: res.response })
  } catch {
    dialogueMessages.value.push({ role: 'npc', text: '……（沉默）' })
  }

  await nextTick()
  if (dialogueBody.value) {
    dialogueBody.value.scrollTop = dialogueBody.value.scrollHeight
  }
}

function determineLayer(): string {
  if (!currentNpc.value) return 'surface'
  const visited = visitedScenes.value.length
  const collected = collectedArtifacts.value.length
  if (collected >= 4) return 'monologue'
  if (visited >= 3) return 'deep'
  if (visited >= 1) return 'middle'
  return 'surface'
}

// 收集信物
async function collectNewArtifact(artifactId: string) {
  if (collectedArtifacts.value.includes(artifactId)) return
  try {
    const res = await collectArtifact(artifactId)
    if (res.success) {
      collectedArtifacts.value.push(artifactId)
      collectedArtifact.value = res.artifact
      showArtifactPopup.value = true
    }
  } catch (e) {
    console.error('收集失败:', e)
  }
}
</script>

<style scoped>
.game {
  position: relative;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
}

/* 背景 */
.bg-layer {
  position: fixed;
  inset: 0;
  z-index: 0;
}
.bg-scene {
  width: 100%;
  height: 100%;
}
.bg-vignette {
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse at center, transparent 40%, rgba(10,10,10,0.8));
}

/* 顶部栏 */
.top-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 24px;
  background: linear-gradient(to bottom, rgba(10,10,10,0.9), transparent);
  backdrop-filter: blur(8px);
}
.back-btn {
  background: none;
  border: 1px solid rgba(255,215,0,0.3);
  color: #FFD700;
  padding: 6px 16px;
  border-radius: 20px;
  cursor: pointer;
}
.era-info {
  display: flex;
  gap: 12px;
  align-items: center;
}
.era-name {
  color: #FFD700;
  font-weight: 700;
  font-size: 1.1rem;
}
.scene-name {
  color: #b8a88a;
  font-size: 0.9rem;
}
.progress-dots {
  display: flex;
  gap: 8px;
}
.dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: rgba(255,255,255,0.2);
  cursor: pointer;
  transition: all 0.3s;
}
.dot.active {
  background: #FFD700;
  box-shadow: 0 0 8px rgba(255,215,0,0.5);
}
.dot.visited {
  background: rgba(255,215,0,0.5);
}

/* 热区 */
.hotspot-layer {
  position: fixed;
  inset: 0;
  z-index: 5;
}
.hotspot {
  position: absolute;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  border-radius: 12px;
  transition: all 0.3s;
}
.hotspot:hover {
  background: rgba(255,215,0,0.15);
}
.hotspot::after {
  content: '';
  position: absolute;
  inset: -4px;
  border: 2px solid var(--pulse-color, #FFD700);
  border-radius: 14px;
  animation: pulse 2s infinite;
  opacity: 0.6;
}
.hotspot.collected::after {
  animation: none;
  opacity: 0.2;
}
@keyframes pulse {
  0%, 100% { transform: scale(1); opacity: 0.6; }
  50% { transform: scale(1.05); opacity: 0.3; }
}
.hotspot__icon {
  font-size: 1.8rem;
}
.hotspot__label {
  font-size: 0.75rem;
  color: #e0d5c0;
  background: rgba(10,10,10,0.7);
  padding: 2px 8px;
  border-radius: 8px;
  margin-top: 4px;
}

/* 叙事面板 */
.narrative-float {
  position: fixed;
  bottom: 80px;
  left: 24px;
  width: 420px;
  max-width: calc(100vw - 48px);
  background: rgba(20,18,14,0.92);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255,215,0,0.15);
  border-radius: 12px;
  padding: 20px;
  z-index: 15;
}
.narrative-phase {
  color: #FFD700;
  font-size: 0.85rem;
  font-weight: 600;
  margin-bottom: 8px;
}
.narrative-text {
  color: #e0d5c0;
  font-size: 0.95rem;
  line-height: 1.8;
  margin-bottom: 12px;
}
.narrative-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.narrative-nav button {
  background: rgba(255,215,0,0.15);
  border: 1px solid rgba(255,215,0,0.3);
  color: #FFD700;
  padding: 4px 12px;
  border-radius: 16px;
  cursor: pointer;
  font-size: 0.85rem;
}
.narrative-nav span {
  color: #8a7d6b;
  font-size: 0.85rem;
}

/* 对话面板 */
.dialogue-float {
  position: fixed;
  top: 0;
  right: -440px;
  width: 420px;
  height: 100vh;
  background: rgba(20,18,14,0.95);
  backdrop-filter: blur(16px);
  border-left: 1px solid rgba(255,215,0,0.15);
  display: flex;
  flex-direction: column;
  z-index: 20;
  transition: right 0.3s ease;
}
.dialogue-float.open {
  right: 0;
}
.dialogue-header {
  padding: 16px 20px;
  border-bottom: 1px solid rgba(255,215,0,0.1);
  display: flex;
  align-items: center;
  gap: 12px;
}
.npc-name {
  color: #FFD700;
  font-weight: 700;
  font-size: 1.1rem;
}
.npc-title {
  color: #8a7d6b;
  font-size: 0.85rem;
  flex: 1;
}
.close-btn {
  background: none;
  border: none;
  color: #8a7d6b;
  font-size: 1.2rem;
  cursor: pointer;
}
.dialogue-body {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}
.message {
  margin-bottom: 16px;
  max-width: 85%;
}
.message.user {
  margin-left: auto;
}
.message__text {
  padding: 10px 16px;
  border-radius: 12px;
  font-size: 0.95rem;
  line-height: 1.6;
}
.message.npc .message__text {
  background: rgba(255,215,0,0.1);
  color: #e0d5c0;
  border-bottom-left-radius: 4px;
}
.message.user .message__text {
  background: rgba(100,149,237,0.2);
  color: #e0d5c0;
  border-bottom-right-radius: 4px;
}
.dialogue-input {
  display: flex;
  gap: 8px;
  padding: 16px 20px;
  border-top: 1px solid rgba(255,215,0,0.1);
}
.dialogue-input input {
  flex: 1;
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,215,0,0.2);
  border-radius: 20px;
  padding: 8px 16px;
  color: #e0d5c0;
  font-size: 0.95rem;
  outline: none;
}
.dialogue-input input::placeholder {
  color: #5a5040;
}
.dialogue-input button {
  background: rgba(255,215,0,0.2);
  border: 1px solid rgba(255,215,0,0.4);
  color: #FFD700;
  padding: 8px 20px;
  border-radius: 20px;
  cursor: pointer;
}

/* 信物弹窗 */
.artifact-popup {
  position: fixed;
  inset: 0;
  background: rgba(10,10,10,0.85);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 30;
}
.artifact-card {
  background: #1a1816;
  border: 1px solid rgba(255,215,0,0.3);
  border-radius: 16px;
  padding: 40px;
  max-width: 400px;
  text-align: center;
}
.artifact-icon {
  font-size: 4rem;
  margin-bottom: 16px;
}
.artifact-card h3 {
  color: #FFD700;
  font-size: 1.5rem;
  margin-bottom: 12px;
}
.artifact-desc {
  color: #e0d5c0;
  font-size: 0.95rem;
  line-height: 1.6;
  margin-bottom: 12px;
}
.artifact-context {
  color: #8a7d6b;
  font-size: 0.85rem;
  line-height: 1.5;
  margin-bottom: 20px;
}
.artifact-card button {
  background: rgba(255,215,0,0.2);
  border: 1px solid rgba(255,215,0,0.4);
  color: #FFD700;
  padding: 10px 32px;
  border-radius: 24px;
  font-size: 1rem;
  cursor: pointer;
}

/* 底部操作栏 */
.bottom-dock {
  position: fixed;
  bottom: 16px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: 8px;
  z-index: 15;
  background: rgba(20,18,14,0.9);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255,215,0,0.15);
  border-radius: 24px;
  padding: 8px 16px;
}
.dock-btn {
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,215,0,0.2);
  color: #b8a88a;
  padding: 8px 16px;
  border-radius: 16px;
  cursor: pointer;
  font-size: 0.85rem;
  white-space: nowrap;
  transition: all 0.2s;
}
.dock-btn:hover, .dock-btn.active {
  background: rgba(255,215,0,0.15);
  color: #FFD700;
  border-color: rgba(255,215,0,0.4);
}

@media (max-width: 768px) {
  .narrative-float { left: 12px; right: 12px; width: auto; bottom: 90px; }
  .dialogue-float { width: 100%; right: -100%; }
  .bottom-dock { flex-wrap: wrap; justify-content: center; max-width: calc(100vw - 32px); }
}
</style>
