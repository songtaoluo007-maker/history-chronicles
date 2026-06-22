<template>
  <div class="home">
    <!-- 顶部标题 -->
    <header class="header">
      <h1 class="title">史鉴</h1>
      <p class="subtitle">以旁观者视角，见证中华五千年</p>
    </header>

    <!-- 时代卡片网格 -->
    <div class="era-grid">
      <div
        v-for="era in eras"
        :key="era.id"
        class="era-card"
        :style="{ '--theme': era.themeColor, '--accent': era.accentColor }"
        @click="enterEra(era)"
      >
        <div class="era-card__bg" />
        <div class="era-card__content">
          <div class="era-card__period">{{ era.period }}</div>
          <h2 class="era-card__name">{{ era.name }}</h2>
          <p class="era-card__subtitle">{{ era.subtitle }}</p>
          <p class="era-card__desc">{{ era.description }}</p>
          <div class="era-card__footer">
            <span v-if="era.isFree" class="era-card__badge era-card__badge--free">免费体验</span>
            <span v-else class="era-card__badge era-card__badge--paid">¥{{ era.price }} 解锁</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 底部入口 -->
    <div class="bottom-bar">
      <router-link to="/gallery" class="gallery-btn">🏺 信物图鉴</router-link>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import type { Era } from '../types/game'
import { getEras } from '../api'

const router = useRouter()
const eras = ref<Era[]>([])

onMounted(async () => {
  try {
    eras.value = await getEras()
  } catch (e) {
    console.error('加载时代失败:', e)
    // 使用硬编码数据作为fallback
    eras.value = [
      {
        id: 'xia_shang_zhou',
        name: '夏商周',
        subtitle: '青铜之光——文明的曙光',
        period: 'BC2070-BC256',
        description: '从大禹治水到烽火戏诸侯，见证中华文明从部落联盟走向封建王朝的千年历程。',
        themeColor: '#2D5A27',
        accentColor: '#8B4513',
        bgMusic: '',
        isFree: true,
        price: 0,
        order: 1
      },
      {
        id: 'qin_han',
        name: '秦汉',
        subtitle: '天下一统——帝国的崛起',
        period: 'BC221-AD220',
        description: '从秦始皇统一六国到司马迁忍辱著史，见证中华第一个大一统帝国的崛起与辉煌。',
        themeColor: '#8B0000',
        accentColor: '#FFD700',
        bgMusic: '',
        isFree: false,
        price: 6,
        order: 2
      }
    ]
  }
})

function enterEra(era: Era) {
  if (!era.isFree) {
    alert('该时代尚未解锁，敬请期待！')
    return
  }
  router.push(`/game/${era.id}`)
}
</script>

<style scoped>
.home {
  min-height: 100vh;
  padding: 40px 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.header {
  text-align: center;
  margin-bottom: 60px;
}

.title {
  font-size: 4rem;
  font-weight: 900;
  background: linear-gradient(135deg, #FFD700, #B8860B);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  text-shadow: 0 0 40px rgba(255, 215, 0, 0.3);
  letter-spacing: 0.2em;
}

.subtitle {
  font-size: 1.2rem;
  color: #8a7d6b;
  margin-top: 12px;
  letter-spacing: 0.3em;
}

.era-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
  gap: 24px;
  padding: 0 20px;
}

.era-card {
  position: relative;
  border-radius: 16px;
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.3s, box-shadow 0.3s;
  background: #1a1a1a;
  border: 1px solid rgba(255, 215, 0, 0.1);
}

.era-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.5), 0 0 20px var(--theme);
}

.era-card__bg {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, var(--theme), transparent 60%);
  opacity: 0.3;
}

.era-card__content {
  position: relative;
  padding: 32px;
}

.era-card__period {
  font-size: 0.85rem;
  color: var(--accent);
  letter-spacing: 0.2em;
  margin-bottom: 8px;
}

.era-card__name {
  font-size: 2rem;
  font-weight: 800;
  color: #fff;
  margin-bottom: 4px;
}

.era-card__subtitle {
  font-size: 1rem;
  color: #b8a88a;
  margin-bottom: 16px;
}

.era-card__desc {
  font-size: 0.9rem;
  color: #8a7d6b;
  line-height: 1.6;
  margin-bottom: 20px;
}

.era-card__footer {
  display: flex;
  justify-content: flex-end;
}

.era-card__badge {
  padding: 6px 16px;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 600;
}

.era-card__badge--free {
  background: rgba(46, 139, 87, 0.3);
  color: #90EE90;
  border: 1px solid rgba(46, 139, 87, 0.5);
}

.era-card__badge--paid {
  background: rgba(255, 215, 0, 0.15);
  color: #FFD700;
  border: 1px solid rgba(255, 215, 0, 0.3);
}

.bottom-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  display: flex;
  justify-content: center;
  padding: 16px;
  background: linear-gradient(transparent, rgba(10, 10, 10, 0.95));
}

.gallery-btn {
  padding: 12px 32px;
  background: rgba(255, 215, 0, 0.15);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 24px;
  color: #FFD700;
  text-decoration: none;
  font-size: 1rem;
  transition: background 0.2s;
}

.gallery-btn:hover {
  background: rgba(255, 215, 0, 0.25);
}

@media (max-width: 768px) {
  .title { font-size: 2.5rem; }
  .era-grid { grid-template-columns: 1fr; padding: 0; }
}
</style>
