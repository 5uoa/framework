<template>
  <!-- 新增 / 编辑弹窗 -->
  <el-dialog
    v-model="dialogVisible"
    :title="dialogTitle"
    :width="fullscreen ? '100%' : '1000px'"
    :fullscreen="fullscreen"
    :show-close="false"
    class="label-top edit-dialog"
    @opened="clearValidation"
  >
    <template #header>
      <span class="dialog-title">{{ dialogTitle }}</span>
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
        <el-button @click="handleCancel" title="关闭" text>
          <el-icon>
            <Close />
          </el-icon>
        </el-button>
      </div>
    </template>
    <el-scrollbar class="dialog-content">
      <el-form
        ref="dialogFormRef"
        :model="form"
        :rules="rules"
        class="form-layout"
      >
        <div class="form-row">
          <el-form-item v-if="form.id" label="ID" class="form-item w1">
            <el-input :model-value="form.id" disabled />
          </el-form-item>
          <el-form-item label="名称" prop="name" class="form-item w1">
            <el-input
              v-model="form.name"
              maxlength="100"
              placeholder="请输入名称"
            />
          </el-form-item>
          <el-form-item label="排序" prop="sort" class="form-item w1">
            <el-input-number
              v-model="form.sort"
              :min="0"
              :max="9999"
              controls-position="right"
              class="full-width"
            />
          </el-form-item>
          <el-form-item label="状态" prop="status" class="form-item w1">
            <el-switch
              v-model="form.status"
              :active-value="1"
              :inactive-value="0"
            />
          </el-form-item>
        </div>
        <div v-if="form.id" class="form-row">
          <el-form-item label="创建时间" class="form-item w1">
            <el-input
              :model-value="formatDateTime(form.createTime)"
              disabled
            />
          </el-form-item>
          <el-form-item label="更新时间" class="form-item w1">
            <el-input
              :model-value="formatDateTime(form.updateTime)"
              disabled
            />
          </el-form-item>
        </div>
        <div class="form-row">
          <el-form-item label="描述" prop="description" class="form-item w2">
            <el-input
              v-model="form.description"
              type="textarea"
              :rows="4"
              maxlength="500"
              show-word-limit
              placeholder="请输入描述"
            />
          </el-form-item>
          <el-form-item label="备注" prop="remark" class="form-item w2">
            <el-input
              v-model="form.remark"
              type="textarea"
              :rows="4"
              maxlength="200"
              show-word-limit
              placeholder="请输入备注"
            />
          </el-form-item>
        </div>
      </el-form>
    </el-scrollbar>
    <template #footer>
      <el-button type="primary" :loading="saving" @click="handleSubmit">
        确定
      </el-button>
      <el-button :disabled="saving" @click="handleCancel">取消</el-button>
    </template>
  </el-dialog>

  <!-- 新增 / 编辑抽屉 -->
  <el-drawer
    v-model="drawerVisible"
    :title="dialogTitle"
    direction="rtl"
    :size="fullscreen ? '100%' : '1000px'"
    :show-close="false"
    class="label-top edit-drawer"
    @opened="clearValidation"
  >
    <template #header>
      <span class="dialog-title">{{ dialogTitle }}</span>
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
        <el-button @click="handleCancel" title="关闭" text>
          <el-icon>
            <Close />
          </el-icon>
        </el-button>
      </div>
    </template>
    <el-scrollbar class="drawer-body">
      <el-form
        ref="drawerFormRef"
        :model="form"
        :rules="rules"
        class="form-layout"
      >
        <div class="form-row">
          <el-form-item v-if="form.id" label="ID" class="form-item w1">
            <el-input :model-value="form.id" disabled />
          </el-form-item>
          <el-form-item label="名称" prop="name" class="form-item w1">
            <el-input
              v-model="form.name"
              maxlength="100"
              placeholder="请输入名称"
            />
          </el-form-item>
          <el-form-item label="排序" prop="sort" class="form-item w1">
            <el-input-number
              v-model="form.sort"
              :min="0"
              :max="9999"
              controls-position="right"
              class="full-width"
            />
          </el-form-item>
          <el-form-item label="状态" prop="status" class="form-item w1">
            <el-switch
              v-model="form.status"
              :active-value="1"
              :inactive-value="0"
            />
          </el-form-item>
        </div>
        <div v-if="form.id" class="form-row">
          <el-form-item label="创建时间" class="form-item w1">
            <el-input
              :model-value="formatDateTime(form.createTime)"
              disabled
            />
          </el-form-item>
          <el-form-item label="更新时间" class="form-item w1">
            <el-input
              :model-value="formatDateTime(form.updateTime)"
              disabled
            />
          </el-form-item>
        </div>
        <div class="form-row">
          <el-form-item label="描述" prop="description" class="form-item w2">
            <el-input
              v-model="form.description"
              type="textarea"
              :rows="4"
              maxlength="500"
              show-word-limit
              placeholder="请输入描述"
            />
          </el-form-item>
          <el-form-item label="备注" prop="remark" class="form-item w2">
            <el-input
              v-model="form.remark"
              type="textarea"
              :rows="4"
              maxlength="200"
              show-word-limit
              placeholder="请输入备注"
            />
          </el-form-item>
        </div>
      </el-form>
    </el-scrollbar>
    <template #footer>
      <el-button type="primary" :loading="saving" @click="handleSubmit">
        确定
      </el-button>
      <el-button :disabled="saving" @click="handleCancel">取消</el-button>
    </template>
  </el-drawer>
</template>

<script setup>
import { computed, nextTick, ref, watch } from "vue";
import { Close, FullScreen, Monitor, Tickets } from "@element-plus/icons-vue";

const { visible, displayMode, demo, saving } = defineProps({
  visible: { type: Boolean, default: false },
  displayMode: {
    type: String,
    default: "dialog",
    validator: (value) => ["dialog", "drawer"].includes(value),
  },
  demo: { type: Object, default: () => ({}) },
  saving: { type: Boolean, default: false },
});

const emit = defineEmits(["update:visible", "update:displayMode", "submit"]);

const createEmptyForm = () => ({
  id: null,
  name: "",
  description: "",
  sort: 0,
  status: 1,
  remark: "",
  createTime: null,
  updateTime: null,
});

const dialogFormRef = ref(null);
const drawerFormRef = ref(null);
const form = ref(createEmptyForm());
const fullscreen = ref(false);

const activeFormRef = computed(() =>
  displayMode === "drawer" ? drawerFormRef.value : dialogFormRef.value,
);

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

const dialogTitle = computed(() => (form.value.id ? "编辑示例" : "新增示例"));

const rules = {
  name: [
    { required: true, message: "请输入名称", trigger: "blur" },
    { max: 100, message: "名称不能超过 100 个字符", trigger: "blur" },
  ],
};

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

const clearValidation = () => {
  dialogFormRef.value?.clearValidate();
  drawerFormRef.value?.clearValidate();
};

watch(
  () => [demo, visible],
  () => {
    if (!visible) return;
    form.value = {
      ...createEmptyForm(),
      ...demo,
      createTime: demo?.createTime ?? demo?.create_time ?? null,
      updateTime: demo?.updateTime ?? demo?.update_time ?? null,
    };
    nextTick(clearValidation);
  },
  { deep: true, immediate: true },
);

const toggleFullscreen = () => {
  fullscreen.value = !fullscreen.value;
};

const switchDisplayMode = (mode) => {
  emit("update:displayMode", mode);
};

const handleCancel = () => {
  if (!saving) emit("update:visible", false);
};

const handleSubmit = async () => {
  try {
    await activeFormRef.value?.validate();
    emit("submit", {
      id: form.value.id,
      name: form.value.name?.trim(),
      description: form.value.description || "",
      sort: form.value.sort ?? 0,
      status: form.value.status ? 1 : 0,
      remark: form.value.remark || "",
    });
  } catch {
    // 表单校验未通过时保持在当前窗口，由表单项展示错误提示。
  }
};
</script>

<style scoped>
.dialog-title {
  font-size: 16px;
  line-height: 24px;
}

.dialog-header-actions {
  gap: 8px;
  float: right;
}

.full-width {
  width: 100%;
}

.dialog-content,
.drawer-body {
  width: 100%;
  height: 100%;
  min-height: 0;
}
</style>
