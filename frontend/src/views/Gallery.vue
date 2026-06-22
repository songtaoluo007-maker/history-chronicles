<template>
  <div class="gallery">
    <header class="header">
      <button class="back-btn" @click="router.push('/')">← 返回</button>
      <h1>🏺 信物图鉴</h1>
      <p class="count">已收集 {{ collectedCount }} / {{ artifacts.length }}</p>
    </header>

    <div class="artifact-grid">
      <div
        v-for="a in artifacts"
        :key="a.id"
        class="artifact-item"
        :class="{ locked: !isCollected(a.id) }"
        @click="showDetail(a)"
      >
        <div class="artifact-item__icon">
          {{ isCollected(a.id) ? '🏺' : '🔒' }}
        </div>
        <div class="artifact-item__name">
          {{ isCollected(a.id) ? a.name : '???' }}
        </div>
        <div class="artifact-item__rarity">
          {{ rarityStars(a.rarity) }}
        </div>
      </div>
    </div>

    <!-- 详情弹窗 -->
    <div class="detail-popup" v-if="selectedArtifact" @click.self="selectedArtifact = null">
      <div class="detail-card">
        <div class="detail-icon">🏺</div>
        <h2>{{ selectedArtifact.name }}</h2>
        <div class="detail-rarity">{{ rarityStars(selectedArtifact.rarity) }}</div>
        <p class="detail-desc">{{ selectedArtifact.description }}</p>
        <div class="detail-section">
          <h4>历史背景</h4>
          <p>{{ selectedArtifact.historicalContext }}</p>
        </div>
        <div class="detail-section">
          <h4>关联事件</h4>
          <p>{{ selectedArtifact.relationToEvent }}</p>
        </div>
        <button @click="selectedArtifact = null">关闭</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import type { Artifact } from '../types/game'
import { getArtifacts } from '../api'

const router = useRouter()
const artifacts = ref<Artifact[]>([])
const collectedIds = ref<string[]>([])
const selectedArtifact = ref<Artifact | null>(null)

const collectedCount = computed(() => collectedIds.value.length)

onMounted(async () => {
  try {
    artifacts.value = await getArtifacts()
  } catch (e) {
    console.error('加载信物失败:', e)
  }
  // 从localStorage读取收集进度
  const saved = localStorage.getItem('hc_collected')
  if (saved) collectedIds.value = JSON.parse(saved)
})

function isCollected(id: string): boolean {
  return collectedIds.value.includes(id)
}

function rarityStars(rarity: string): string {
  switch (rarity) {
    case 'legendary': return '⭐⭐⭐ 传说'
    case 'rare': return '⭐⭐ 稀有'
    default: return '⭐ 普通'
  }
}

function showDetail(artifact: Artifact) {
  if (!isCollected(artifact.id)) return
  selectedArtifact.value = artifact
}
</script>

<style scoped>
.gallery {
  min-height: 100vh;
  padding: 20px;
  max-width: 1000px;
  margin: 0 auto;
}

.header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 40px;
  padding-bottom: 20px;
  border-bottom: 1px solid rgba(255,215,0,0.15);
}

.back-btn {
  background: none;
  border: 1px solid rgba(255,215,0,0.3);
  color: #FFD700;
  padding: 6px 16px;
  border-radius: 20px;
  cursor: pointer;
}

.header h1 {
  flex: 1;
  color: #FFD700;
  font-size: 1.5rem;
}

.count {
  color: #8a7d6b;
  font-size: 0.9rem;
}

.artifact-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 16px;
}

.artifact-item {
  background: #1a1816;
  border: 1px solid rgba(255,215,0,0.15);
  border-radius: 12px;
  padding: 20px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
}

.artifact-item:hover:not(.locked) {
  border-color: rgba(255,215,0,0.4);
  transform: translateY(-2px);
}

.artifact-item.locked {
  opacity: 0.4;
  cursor: default;
}

.artifact-item__icon {
  font-size: 2.5rem;
  margin-bottom: 8px;
}

.artifact-item__name {
  color: #e0d5c0;
  font-size: 0.95rem;
  font-weight: 600;
  margin-bottom: 4px;
}

.artifact-item__rarity {
  color: #8a7d6b;
  font-size: 0.8rem;
}

.detail-popup {
  position: fixed;
  inset: 0;
  background: rgba(10,10,10,0.85);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 20;
}

.detail-card {
  background: #1a1816;
  border: 1px solid rgba(255,215,0,0.3);
  border-radius: 16px;
  padding: 40px;
  max-width: 480px;
  max-height: 80vh;
  overflow-y: auto;
}

.detail-icon {
  font-size: 4rem;
  text-align: center;
  margin-bottom: 12px;
}

.detail-card h2 {
  color: #FFD700;
  text-align: center;
  font-size: 1.5rem;
  margin-bottom: 4px;
}

.detail-rarity {
  text-align: center;
  color: #8a7d6b;
  font-size: 0.85rem;
  margin-bottom: 16px;
}

.detail-desc {
  color: #e0d5c0;
  font-size: 0.95rem;
  line-height: 1.8;
  margin-bottom: 20px;
}

.detail-section {
  margin-bottom: 16px;
}

.detail-section h4 {
  color: #FFD700;
  font-size: 0.9rem;
  margin-bottom: 6px;
}

.detail-section p {
  color: #b8a88a;
  font-size: 0.9rem;
  line-height: 1.6;
}

.detail-card button {
  display: block;
  width: 100%;
  margin-top: 20px;
  background: rgba(255,215,0,0.2);
  border: 1px solid rgba(255,215,0,0.4);
  color: #FFD700;
  padding: 10px;
  border-radius: 24px;
  font-size: 1rem;
  cursor: pointer;
}
</style>
