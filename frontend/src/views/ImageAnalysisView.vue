<template>
  <div class="image-analysis-view">
    <ImageAnalysis />
  </div>
</template>

<script>
import ImageAnalysis from '../components/ImageAnalysis.vue'

export default {
  name: 'ImageAnalysisView',
  components: {
    ImageAnalysis
  }
}
</script>

<style scoped>
.image-analysis-view {
  padding: 20px;
  min-height: calc(100vh - 120px);
}
</style>