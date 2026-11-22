<template>
  <!-- 详细信息弹窗 -->
  <el-dialog
    v-model="dialogVisible"
    :title="detailTitle"
    :width="fullscreen ? '100%' : '1000px'"
    :fullscreen="fullscreen"
    :show-close="false"
    class="detail-dialog label-top"
  >
    <template #header>
      <span class="dialog-title">{{ detailTitle }}</span>
      <div class="dialog-header-actions">
        <el-button @click="toggleFullscreen" title="全屏" text>
          <el-icon>
            <FullScreen />
          </el-icon>
        </el-button>
        <el-button @click="switchDisplayMode('drawer')" title="切换为抽屉" text>
          <el-icon>
            <Tickets />
          </el-icon>
        </el-button>
        <el-button @click="handleClose" title="关闭" text>
          <el-icon>
            <Close />
          </el-icon>
        </el-button>
      </div>
    </template>
    <div class="dialog-body">
      <div class="detail-container">
        <div class="detail-actions">
          <el-button v-if="canUpdate" @click="emit('edit', currentRow)" text>
            <el-icon class="btn-icon">
              <Edit />
            </el-icon>
            编辑
          </el-button>
          <el-button v-if="canDelete" @click="emit('delete', currentRow)" text>
            <el-icon class="btn-icon">
              <Delete />
            </el-icon>
            删除
          </el-button>
          <el-button @click="prevDetail" :disabled="currentIndex <= 0" text>
            <el-icon>
              <ArrowLeft />
            </el-icon>
          </el-button>
          <el-button
            @click="nextDetail"
            :disabled="currentIndex >= data.length - 1"
            text
          >
            <el-icon>
              <ArrowRight />
            </el-icon>
          </el-button>
        </div>
        <el-scrollbar class="detail-content">
          <el-form :model="currentRow" class="form-layout">
            <div class="form-row">
              <el-form-item label="ID" class="form-item w1">
                <el-input :model-value="displayValue(currentRow?.id)" readonly />
              </el-form-item>
              <el-form-item label="名称" class="form-item w1">
                <el-input
                  :model-value="displayValue(currentRow?.name)"
                  readonly
                />
              </el-form-item>
              <el-form-item label="排序" class="form-item w1">
                <el-input
                  :model-value="displayValue(currentRow?.sort)"
                  readonly
                />
              </el-form-item>
              <el-form-item label="状态" class="form-item w1">
                <el-input
                  :model-value="currentRow?.status === 1 ? '启用' : '禁用'"
                  readonly
                />
              </el-form-item>
            </div>
            <div class="form-row">
              <el-form-item label="创建时间" class="form-item w1">
                <el-input
                  :model-value="formatDateTime(currentRow?.createTime)"
                  readonly
                />
              </el-form-item>
              <el-form-item label="更新时间" class="form-item w1">
                <el-input
                  :model-value="formatDateTime(currentRow?.updateTime)"
                  readonly
                />
              </el-form-item>
            </div>
            <div class="form-row">
              <el-form-item label="描述" class="form-item w2">
                <el-input
                  :model-value="displayValue(currentRow?.description)"
                  type="textarea"
                  :rows="4"
                  readonly
                />
              </el-form-item>
              <el-form-item label="备注" class="form-item w2">
                <el-input
                  :model-value="displayValue(currentRow?.remark)"
                  type="textarea"
                  :rows="4"
                  readonly
                />
              </el-form-item>
            </div>
          </el-form>
        </el-scrollbar>
      </div>
    </div>
  </el-dialog>

  <!-- 详细信息抽屉 -->
  <el-drawer
    v-model="drawerVisible"
    :title="detailTitle"
    direction="rtl"
    :size="fullscreen ? '100%' : '1000px'"
    :show-close="false"
    class="detail-drawer label-top"
  >
    <template #header>
      <span class="dialog-title">{{ detailTitle }}</span>
      <div class="dialog-header-actions">
        <el-button @click="toggleFullscreen" title="全屏" text>
          <el-icon>
            <FullScreen />
          </el-icon>
        </el-button>
        <el-button @click="switchDisplayMode('dialog')" title="切换为弹窗" text>
          <el-icon>
            <Monitor />
          </el-icon>
        </el-button>
        <el-button @click="handleClose" title="关闭" text>
          <el-icon>
            <Close />
          </el-icon>
        </el-button>
      </div>
    </template>
    <div class="drawer-body">
      <div class="detail-container">
        <div class="detail-actions">
          <el-button v-if="canUpdate" @click="emit('edit', currentRow)" text>
            <el-icon class="btn-icon">
              <Edit />
            </el-icon>
            编辑
          </el-button>
          <el-button v-if="canDelete" @click="emit('delete', currentRow)" text>
            <el-icon class="btn-icon">
              <Delete />
            </el-icon>
            删除
          </el-button>
          <el-button @click="prevDetail" :disabled="currentIndex <= 0" text>
            <el-icon>
              <ArrowLeft />
            </el-icon>
          </el-button>
          <el-button
            @click="nextDetail"
            :disabled="currentIndex >= data.length - 1"
            text
          >
            <el-icon>
              <ArrowRight />
            </el-icon>
          </el-button>
        </div>
        <div class="detail-content">
          <el-form :model="currentRow" class="form-layout">
            <div class="form-row">
              <el-form-item label="ID" class="form-item w1">
                <el-input :model-value="displayValue(currentRow?.id)" readonly />
              </el-form-item>
              <el-form-item label="名称" class="form-item w1">
                <el-input
                  :model-value="displayValue(currentRow?.name)"
                  readonly
                />
              </el-form-item>
              <el-form-item label="排序" class="form-item w1">
                <el-input
                  :model-value="displayValue(currentRow?.sort)"
                  readonly
                />
              </el-form-item>
              <el-form-item label="状态" class="form-item w1">
                <el-input
                  :model-value="currentRow?.status === 1 ? '启用' : '禁用'"
                  readonly
                />
              </el-form-item>
            </div>
            <div class="form-row">
              <el-form-item label="创建时间" class="form-item w1">
                <el-input
                  :model-value="formatDateTime(currentRow?.createTime)"
                  readonly
                />
              </el-form-item>
              <el-form-item label="更新时间" class="form-item w1">
                <el-input
                  :model-value="formatDateTime(currentRow?.updateTime)"
                  readonly
                />
              </el-form-item>
            </div>
            <div class="form-row">
              <el-form-item label="描述" class="form-item w2">
                <el-input
                  :model-value="displayValue(currentRow?.description)"
                  type="textarea"
                  :rows="4"
                  readonly
                />
              </el-form-item>
              <el-form-item label="备注" class="form-item w2">
                <el-input
                  :model-value="displayValue(currentRow?.remark)"
                  type="textarea"
                  :rows="4"
                  readonly
                />
              </el-form-item>
            </div>
          </el-form>
        </div>
      </div>
    </div>
  </el-drawer>
</template>

<script setup>
import { computed, ref } from "vue";
import { ElMessage } from "element-plus";
import {
  ArrowLeft,
  ArrowRight,
  Close,
  Delete,
  Edit,
  FullScreen,
  Monitor,
  Tickets,
} from "@element-plus/icons-vue";

const {
  visible,
  displayMode,
  currentRow,
  currentIndex,
  data,
  canUpdate,
  canDelete,
} = defineProps({
  visible: { type: Boolean, default: false },
  displayMode: {
    type: String,
    default: "dialog",
    validator: (value) => ["dialog", "drawer"].includes(value),
  },
  currentRow: { type: Object, default: null },
  currentIndex: { type: Number, default: -1 },
  data: { type: Array, default: () => [] },
  canUpdate: { type: Boolean, default: false },
  canDelete: { type: Boolean, default: false },
});

const emit = defineEmits([
  "update:visible",
  "update:displayMode",
  "update:currentRow",
  "update:currentIndex",
  "edit",
  "delete",
]);

const fullscreen = ref(false);

const dialogVisible = computed({
  get: () => visible && displayMode === "dialog",
  set: (value) => {
    if (!value && displayMode === "dialog") {
      emit("update:visible", false);
    }
  },
});

const drawerVisible = computed({
  get: () => visible && displayMode === "drawer",
  set: (value) => {
    if (!value && displayMode === "drawer") {
      emit("update:visible", false);
    }
  },
});

const detailTitle = computed(
  () => currentRow?.name || currentRow?.id ? `示例详情 - ${currentRow?.name || currentRow?.id}` : "示例详情",
);

const displayValue = (value) =>
  value === null || value === undefined || value === "" ? "-" : value;

const formatDateTime = (value) => {
  if (!value) return "-";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return String(value);
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  const hours = String(date.getHours()).padStart(2, "0");
  const minutes = String(date.getMinutes()).padStart(2, "0");
  return `${year}-${month}-${day} ${hours}:${minutes}`;
};

const toggleFullscreen = () => {
  fullscreen.value = !fullscreen.value;
};

const switchDisplayMode = (mode) => {
  emit("update:displayMode", mode);
};

const handleClose = () => {
  emit("update:visible", false);
};

const prevDetail = () => {
  if (currentIndex <= 0) {
    ElMessage.warning("已经是第一条");
    return;
  }
  const nextIndex = currentIndex - 1;
  emit("update:currentIndex", nextIndex);
  emit("update:currentRow", data[nextIndex]);
};

const nextDetail = () => {
  if (currentIndex >= data.length - 1) {
    ElMessage.warning("已经是最后一条");
    return;
  }
  const nextIndex = currentIndex + 1;
  emit("update:currentIndex", nextIndex);
  emit("update:currentRow", data[nextIndex]);
};
</script>

<style scoped>
.dialog-title {
  font-size: 16px;
  line-height: 24px;
}

.dialog-header-actions {
  float: right;
}

.dialog-body,
.drawer-body {
  display: flex;
  flex: 1;
  min-height: 0;
  padding: 0;
  overflow-y: auto;
}

.btn-icon {
  margin-right: 4px;
}

.detail-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 5px;
  padding: 0 8px 5px;
}

.detail-container {
  width: 100%;
  min-height: 0;
  padding: 0;
}

.detail-content {
  height: 100%;
  min-height: 0;
}
</style>
