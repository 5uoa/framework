<template>
  <el-container
    class="demo-container"
    :class="{ 'is-filter-open': showAdvancedSearch }"
  >
    <el-main class="org-main demo-main">
      <el-card
        class="demo-card"
      >
        <template #header>
          <div v-if="selected.length === 0" class="card-header">
            <span>
              <el-button
                v-if="canCreate"
                type="primary"
                class="action-btn"
                @click="openEdit()"
              >
                <el-icon><Plus /></el-icon>
                新增示例
              </el-button>
            </span>
            <div class="header-actions">
              <el-input
                v-model="query.keyword"
                placeholder="搜索数据"
                clearable
                class="search-input"
                @keyup.enter="handleSearch"
              >
                <template #prefix>
                  <el-icon><Search /></el-icon>
                </template>
                <template #append>
                  <el-link
                    title="设置搜索字段"
                    underline="never"
                    class="settings-link"
                    @click="searchFieldSettingsVisible = true"
                  >
                    <el-icon><Setting /></el-icon>
                  </el-link>
                </template>
              </el-input>
              <el-button type="primary" @click="handleSearch">
                <el-icon><Search /></el-icon>
                搜索
              </el-button>
              <el-badge
                :value="sortBadgeCount"
                :hidden="sortBadgeCount === 0"
                type="danger"
              >
                <el-button
                  type="primary"
                  class="action-btn"
                  @click="showSortDialog = true"
                >
                  <el-icon><Sort /></el-icon>
                  排序
                </el-button>
              </el-badge>
              <el-badge
                :value="filterBadgeCount"
                :hidden="filterBadgeCount === 0"
                type="danger"
              >
                <div class="filter-split">
                  <el-button
                    type="primary"
                    class="action-btn"
                    @click="showAdvancedSearch = !showAdvancedSearch"
                  >
                    <el-icon><Filter /></el-icon>
                    {{ showAdvancedSearch ? "收起" : "筛选" }}
                  </el-button>
                  <el-dropdown
                    trigger="click"
                    placement="bottom-end"
                    @command="handleFilterPresetCommand"
                  >
                    <el-button type="primary" class="action-btn filter-split-more">
                      <el-icon><ArrowDown /></el-icon>
                    </el-button>
                    <template #dropdown>
                      <el-dropdown-menu>
                        <el-dropdown-item v-if="!filterPresets.length" disabled>
                          暂无保存的筛选条件
                        </el-dropdown-item>
                        <el-dropdown-item
                          v-for="preset in filterPresets"
                          :key="preset.id"
                          :command="preset.id"
                          class="filter-preset-item"
                          :class="{ 'is-active': preset.id === currentPresetId }"
                        >
                          <span class="filter-preset-item-name">{{ preset.name }}</span>
                          <el-icon
                            class="filter-preset-item-action filter-preset-item-delete"
                            @click.stop="handleFilterPresetDelete(preset)"
                          >
                            <Delete />
                          </el-icon>
                        </el-dropdown-item>
                      </el-dropdown-menu>
                    </template>
                  </el-dropdown>
                </div>
              </el-badge>
            </div>
          </div>

          <div v-else class="batch-action-bar">
            <div class="batch-selected-info">已选 {{ selected.length }} 项</div>
            <el-button
              v-if="canDelete"
              type="danger"
              @click="onBatchDelete"
            >
              <el-icon><Delete /></el-icon>
              删除
            </el-button>
            <el-button
              v-if="canUpdate"
              type="warning"
              @click="openBatchEdit"
            >
              <el-icon><Edit /></el-icon>
              批量修改
            </el-button>
          </div>
        </template>

        <div class="main-content">
          <div class="table-area">
            <div class="table-resizer"></div>
            <DemoTable
              :table-data="rows"
              :loading="loading"
              :current-page="query.page"
              :page-size="query.limit"
              :total="total"
              :visible-fields="visibleFieldValues"
              :field-config="fullColumnConfig"
              :sort-rules="sortRules"
              :filter-groups="filterGroups"
              :filter-options="FILTER_FIELD_OPTIONS"
              :header-db-field-map="DEMO_HEADER_DB_FIELD_MAP"
              :can-create="canCreate"
              :can-update="canUpdate"
              :can-delete="canDelete"
              @selectionChange="handleSelectionChange"
              @rowDblclick="openDetail"
              @edit="openEdit"
              @delete="onDelete"
              @copy="openCopy"
              @enable="setRowStatus($event, 1)"
              @disable="setRowStatus($event, 0)"
              @fieldSettings="columnSettingsVisible = true"
              @sizeChange="handleSizeChange"
              @currentChange="handleCurrentChange"
              @headerSort="handleHeaderSort"
              @headerFreeze="handleHeaderFreeze"
              @headerHide="handleHeaderHide"
              @headerFilter="handleHeaderFilter"
            />
          </div>
        </div>
      </el-card>
    </el-main>

    <el-aside
      v-if="showAdvancedSearch"
      width="320px"
      class="advanced-search-aside"
    >
      <FilterPanel
        v-model:filterGroups="filterGroups"
        v-model:groupsLogic="groupsLogic"
        :field-groups="FILTER_FIELD_GROUPS"
        :field-options="FILTER_FIELD_OPTIONS"
        :current-preset-name="currentPresetName"
        :preset-names="presetNames"
        @apply="applyFilter"
        @reset="resetFilter"
        @save="handleFilterPresetSave"
        @save-as="handleFilterPresetSaveAs"
      />
    </el-aside>
  </el-container>

  <DemoEditDialog
    v-model:visible="dialogVisible"
    v-model:display-mode="editDisplayMode"
    :demo="form"
    :saving="saving"
    @submit="onSave"
  />

  <DemoDetailView
    v-model:visible="detailVisible"
    v-model:display-mode="detailDisplayMode"
    v-model:current-row="currentDetailRow"
    v-model:current-index="currentDetailIndex"
    :data="rows"
    :can-update="canUpdate"
    :can-delete="canDelete"
    @edit="handleDetailEdit"
    @delete="handleDetailDelete"
  />

  <BatchModify
    v-model:visible="batchModifyVisible"
    :display-mode="batchModifyDisplayMode"
    :selected-rows="selected"
    :available-fields="DEMO_BATCH_FIELDS"
    :default-selected-fields="['name', 'description', 'sort', 'status']"
    @submit="onBatchUpdate"
  />

  <SortSettingsDialog
    v-model:visible="showSortDialog"
    :sort-rules="sortRules"
    :field-options="SORT_FIELD_OPTIONS"
    @save="saveSortRules"
  />

  <FieldSettingsDialog
    v-model:visible="columnSettingsVisible"
    :fields="visibleFieldValues"
    :field-config="fullColumnConfig"
    :catalog="DEMO_COLUMN_CATALOG"
    :storage-key="COLUMN_SETTINGS_KEY"
    @save="saveColumnSettings"
  />

  <SearchFieldSettingsDialog
    v-model:visible="searchFieldSettingsVisible"
    :fields="searchFields"
    :field-options="SEARCH_FIELD_OPTIONS"
    @save="saveSearchFieldSettings"
  />
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import {
  ArrowDown,
  Delete,
  Edit,
  Filter,
  Plus,
  Search,
  Setting,
  Sort,
} from "@element-plus/icons-vue";
import request from "@/utils/request";
import { hasPermission } from "@/utils/permission";
import { pageSubtitle } from "@/utils/pageSubtitle";
import FieldSettingsDialog from "@/views/organization/components/FieldSettingsDialog.vue";
import FilterPanel from "@/views/organization/components/FilterPanel.vue";
import SortSettingsDialog from "@/views/organization/components/SortSettingsDialog.vue";
import SearchFieldSettingsDialog from "@/views/organization/components/SearchFieldSettingsDialog.vue";
import BatchModify from "@/views/organization/components/BatchModify.vue";
import DemoTable from "./components/DemoTable.vue";
import DemoEditDialog from "./components/DemoEditDialog.vue";
import DemoDetailView from "./components/DemoDetailView.vue";
import "@/views/organization/style/organization.css";

const API = {
  LIST: "/admin/demo/get-demo-list",
  CREATE: "/admin/demo/create-demo",
  UPDATE: "/admin/demo/update-demo",
  DELETE: "/admin/demo/delete-demo",
  BATCH: "/admin/demo/batch-demo",
  BATCH_UPDATE: "/admin/demo/update-demos-batch",
};

// 保存的筛选条件：与组织管理共用后台接口，按登录用户和页面隔离
const FILTER_PRESET_PAGE = "demo";
const FILTER_PRESET_API = {
  list: "/admin/filter-preset/list",
  save: "/admin/filter-preset/save",
  update: "/admin/filter-preset/update",
  delete: "/admin/filter-preset/delete",
};

const COLUMN_SETTINGS_KEY = "demoColumnSettingsV1";
const SEARCH_FIELDS_STORAGE_KEY = "demoSearchFieldsV1";
const SORT_RULES_STORAGE_KEY = "demoSortRulesV1";

const SEARCH_FIELD_OPTIONS = [
  { value: "name", label: "名称" },
  { value: "description", label: "描述" },
  { value: "remark", label: "备注" },
];
const DEFAULT_SEARCH_FIELDS = SEARCH_FIELD_OPTIONS.map((item) => item.value);

const SORT_FIELD_OPTIONS = [
  { value: "id", label: "ID" },
  { value: "name", label: "名称" },
  { value: "description", label: "描述" },
  { value: "sort", label: "排序" },
  { value: "status", label: "状态" },
  { value: "create_time", label: "创建时间" },
  { value: "update_time", label: "更新时间" },
  { value: "remark", label: "备注" },
];

const DEMO_COLUMN_CATALOG = [
  { value: "id", label: "ID", width: 60, fixed: "" },
  { value: "name", label: "名称", width: 160, fixed: "" },
  { value: "description", label: "描述", width: 260, fixed: "" },
  { value: "sort", label: "排序", width: 80, fixed: "" },
  { value: "status", label: "状态", width: 70, fixed: "" },
  { value: "createTime", label: "创建时间", width: 180, fixed: "" },
  { value: "updateTime", label: "更新时间", width: 180, fixed: "" },
  { value: "remark", label: "备注", width: 200, fixed: "" },
];

const DEMO_HEADER_DB_FIELD_MAP = {
  id: "id",
  name: "name",
  description: "description",
  sort: "sort",
  status: "status",
  createTime: "create_time",
  updateTime: "update_time",
  remark: "remark",
};

const DEMO_BATCH_FIELDS = [
  { label: "名称", value: "name" },
  { label: "描述", value: "description" },
  { label: "排序", value: "sort" },
  { label: "状态", value: "status" },
  { label: "备注", value: "remark" },
];

const FILTER_FIELD_GROUPS = [
  {
    label: "示例-基础信息",
    fields: [
      { label: "ID", value: "id" },
      { label: "名称", value: "name" },
      { label: "排序", value: "sort" },
      { label: "状态", value: "status" },
    ],
  },
  {
    label: "示例-内容",
    fields: [
      { label: "描述", value: "description" },
      { label: "备注", value: "remark" },
    ],
  },
  {
    label: "示例-时间",
    fields: [
      { label: "创建时间", value: "create_time" },
      { label: "更新时间", value: "update_time" },
    ],
  },
];
const FILTER_FIELD_OPTIONS = {
  status: [
    { value: 1, label: "启用" },
    { value: 0, label: "禁用" },
  ],
};

const loading = ref(false);
const saving = ref(false);
const rows = ref([]);
const total = ref(0);
const selected = ref([]);
const dialogVisible = ref(false);
const editDisplayMode = ref("dialog");
const detailVisible = ref(false);
const detailDisplayMode = ref("dialog");
const currentDetailRow = ref(null);
const currentDetailIndex = ref(-1);

const query = reactive({ page: 1, limit: 20, keyword: "" });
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
const form = ref(createEmptyForm());
const batchModifyVisible = ref(false);
const batchModifyDisplayMode = ref("dialog");

const columnSettingsVisible = ref(false);
const searchFieldSettingsVisible = ref(false);
const showSortDialog = ref(false);
const showAdvancedSearch = ref(false);

const savedColumnConfig = ref(null);
const searchFields = ref([...DEFAULT_SEARCH_FIELDS]);
const sortRules = ref([]);
const groupsLogic = ref("and");
const filterGroups = ref([
  { groupLogic: "and", conditionLogic: "and", conditions: [] },
]);
const filterPresets = ref([]);
const currentPresetId = ref(null);
const presetSnapshot = ref("");

const canCreate = computed(() => hasPermission("demo:create"));
const canUpdate = computed(() => hasPermission("demo:update"));
const canDelete = computed(() => hasPermission("demo:delete"));
const sortBadgeCount = computed(() => sortRules.value.length);
const filterBadgeCount = computed(() =>
  filterGroups.value.reduce((sum, group) => sum + (group.conditions?.length || 0), 0),
);

const presetNames = computed(() => filterPresets.value.map((preset) => preset.name));
const currentPresetName = computed(
  () => filterPresets.value.find((preset) => preset.id === currentPresetId.value)?.name || "",
);
const filterSignature = () =>
  JSON.stringify({ logic: groupsLogic.value, groups: filterGroups.value });
const currentPresetDirty = computed(
  () => currentPresetId.value !== null && presetSnapshot.value !== filterSignature(),
);
watch(
  [currentPresetName, currentPresetDirty],
  ([name, dirty]) => {
    pageSubtitle.value = name ? (dirty ? `${name} *` : name) : "";
  },
  { immediate: true },
);

const fullColumnConfig = computed(() => {
  const byValue = new Map(DEMO_COLUMN_CATALOG.map((item) => [item.value, item]));
  const list = [];
  if (savedColumnConfig.value) {
    savedColumnConfig.value.forEach((item) => {
      const base = byValue.get(item.value);
      if (!base) return;
      list.push({
        ...base,
        width: item.width ?? base.width,
        fixed: item.fixed ?? base.fixed,
        visible: item.visible !== false,
      });
    });
    DEMO_COLUMN_CATALOG.forEach((base) => {
      if (!list.some((item) => item.value === base.value)) {
        list.push({ ...base, visible: true });
      }
    });
  } else {
    DEMO_COLUMN_CATALOG.forEach((base) => list.push({ ...base, visible: true }));
  }
  return list;
});
const visibleFieldValues = computed(() =>
  fullColumnConfig.value.filter((item) => item.visible).map((item) => item.value),
);

function deepClone(value) {
  return value === undefined || value === null ? null : JSON.parse(JSON.stringify(value));
}

function readStorage(key) {
  try {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : null;
  } catch (error) {
    console.error(`读取本地配置失败: ${key}`, error);
    return null;
  }
}

function writeStorage(key, value) {
  localStorage.setItem(key, JSON.stringify(value));
}

function loadColumnSettings() {
  const saved = readStorage(COLUMN_SETTINGS_KEY);
  savedColumnConfig.value = Array.isArray(saved) && saved.length ? saved : null;
}

function persistDemoColumnConfig(config, visible) {
  const visibleSet = new Set(visible);
  const next = config.map((item) => ({
    value: item.value,
    label: item.label,
    width: item.width,
    fixed: item.fixed || "",
    visible: visibleSet.has(item.value),
  }));
  savedColumnConfig.value = next;
  writeStorage(COLUMN_SETTINGS_KEY, next);
}

function saveColumnSettings() {
  loadColumnSettings();
  ElMessage.success("字段设置已保存");
}

function handleSizeChange(size) {
  query.limit = size;
  loadList();
}

function handleCurrentChange(current) {
  query.page = current;
  loadList();
}

function handleHeaderSort(fieldValue, direction) {
  const field = DEMO_HEADER_DB_FIELD_MAP[fieldValue];
  if (!field || !direction) {
    saveSortRules([]);
    return;
  }
  saveSortRules([{ field, direction }]);
}

function handleHeaderFreeze(fieldValue) {
  const next = fullColumnConfig.value.map((item) =>
    item.value === fieldValue
      ? { ...item, fixed: item.fixed ? "" : "left" }
      : item,
  );
  persistDemoColumnConfig(next, visibleFieldValues.value);
  ElMessage.success(
    next.find((item) => item.value === fieldValue)?.fixed
      ? "已冻结该列"
      : "已取消冻结",
  );
}

function handleHeaderHide(fieldValue) {
  const visible = visibleFieldValues.value.filter((item) => item !== fieldValue);
  persistDemoColumnConfig(
    fullColumnConfig.value.map((item) => ({ ...item })),
    visible,
  );
  ElMessage.success("已隐藏该列");
}

function handleHeaderFilter({ field, operator, value }) {
  const dbField = DEMO_HEADER_DB_FIELD_MAP[field];
  if (!dbField) return;
  const groups = deepClone(filterGroups.value) || [];
  if (!groups.length) {
    groups.push({ groupLogic: "and", conditionLogic: "and", conditions: [] });
  }
  if (!Array.isArray(groups[0].conditions)) groups[0].conditions = [];
  const conditions = groups[0].conditions;
  const index = conditions.findIndex((condition) => condition.field === dbField);
  const noValueOperator = ["is_null", "is_not_null"].includes(operator);
  const isEmpty = !noValueOperator && String(value ?? "").trim() === "";
  if (isEmpty) {
    if (index > -1) conditions.splice(index, 1);
  } else if (index > -1) {
    conditions[index] = { field: dbField, operator, value };
  } else {
    conditions.push({ field: dbField, operator, value });
  }
  filterGroups.value = groups;
  currentPresetId.value = null;
  presetSnapshot.value = "";
  query.page = 1;
  loadList();
}

function loadSearchFieldSettings() {
  const saved = readStorage(SEARCH_FIELDS_STORAGE_KEY);
  if (!Array.isArray(saved)) {
    searchFields.value = [...DEFAULT_SEARCH_FIELDS];
    return;
  }
  const allowed = new Set(SEARCH_FIELD_OPTIONS.map((item) => item.value));
  searchFields.value = saved.filter((field) => allowed.has(field));
}

function saveSearchFieldSettings(fields) {
  if (!Array.isArray(fields) || fields.length === 0) {
    ElMessage.warning("请至少保留一个搜索字段");
    return;
  }
  searchFields.value = [...fields];
  writeStorage(SEARCH_FIELDS_STORAGE_KEY, searchFields.value);
  ElMessage.success("搜索字段设置已保存");
}

function normalizeSortRules(value) {
  return (Array.isArray(value) ? value : [])
    .filter((rule) => rule && rule.field)
    .map((rule) => ({
      field: rule.field,
      direction: rule.direction === "desc" ? "desc" : "asc",
    }));
}

function loadSortRules() {
  const saved = normalizeSortRules(readStorage(SORT_RULES_STORAGE_KEY));
  const allowed = new Set(SORT_FIELD_OPTIONS.map((item) => item.value));
  sortRules.value = saved.filter((rule) => allowed.has(rule.field));
}

function saveSortRules(value) {
  sortRules.value = normalizeSortRules(value);
  writeStorage(SORT_RULES_STORAGE_KEY, sortRules.value);
  query.page = 1;
  loadList();
}

function isCompleteCondition(condition) {
  if (!condition.field) return false;
  if (condition.operator === "is_null" || condition.operator === "is_not_null") return true;
  if (Array.isArray(condition.value)) return condition.value.length > 0;
  return condition.value !== "" && condition.value !== null && condition.value !== undefined;
}

function buildFilterPayload() {
  return filterGroups.value
    .map((group) => ({
      group_logic: group.groupLogic || group.group_logic || "and",
      condition_logic:
        group.conditionLogic || group.condition_logic || group.condLogic || "and",
      conditions: (group.conditions || []).filter(isCompleteCondition),
    }))
    .filter((group) => group.conditions.length > 0);
}

async function loadList() {
  loading.value = true;
  try {
    const res = await request.post(API.LIST, {
      ...query,
      filter: buildFilterPayload(),
      sortRules: sortRules.value,
      searchFields: searchFields.value,
    });
    if (res.code === 200) {
      rows.value = (res.data?.items ?? []).map((row) => ({
        ...row,
        createTime: row.createTime ?? row.create_time ?? null,
        updateTime: row.updateTime ?? row.update_time ?? null,
      }));
      total.value = res.data?.total ?? 0;
    } else {
      ElMessage.error(res.message || "查询失败");
    }
  } finally {
    loading.value = false;
  }
}

function handleSearch() {
  query.page = 1;
  loadList();
}

function applyFilter() {
  query.page = 1;
  loadList();
}

async function loadFilterPresets() {
  try {
    const res = await request.post(FILTER_PRESET_API.list, {
      page: FILTER_PRESET_PAGE,
    });
    filterPresets.value = res.code === 200 ? res.data?.items || [] : [];
  } catch (error) {
    filterPresets.value = [];
  }
}

function applyFilterPreset(preset) {
  const groups = deepClone(preset.filterGroups);
  filterGroups.value =
    Array.isArray(groups) && groups.length
      ? groups.map((group) => ({
          groupLogic: group.groupLogic || group.group_logic || "and",
          conditionLogic:
            group.conditionLogic || group.condition_logic || group.condLogic || "and",
          conditions: Array.isArray(group.conditions) ? group.conditions : [],
        }))
      : [{ groupLogic: "and", conditionLogic: "and", conditions: [] }];
  groupsLogic.value = preset.groupsLogic || "and";
  currentPresetId.value = preset.id;
  presetSnapshot.value = filterSignature();
  showAdvancedSearch.value = true;
  query.page = 1;
  loadList();
}

function handleFilterPresetCommand(presetId) {
  const preset = filterPresets.value.find((item) => item.id === presetId);
  if (preset) applyFilterPreset(preset);
}

async function createFilterPreset(name) {
  try {
    const res = await request.post(FILTER_PRESET_API.save, {
      page: FILTER_PRESET_PAGE,
      name,
      groupsLogic: groupsLogic.value,
      filterGroups: filterGroups.value,
    });
    if (res.code === 200) {
      const savedId = res.data?.id ?? null;
      presetSnapshot.value = filterSignature();
      await loadFilterPresets();
      currentPresetId.value = savedId;
      ElMessage.success("保存成功");
    } else {
      ElMessage.error(res.message || "保存失败");
    }
  } catch (error) {
    ElMessage.error(error.message || "保存失败");
  }
}

async function updateFilterPreset(name) {
  if (currentPresetId.value === null) return;
  try {
    const res = await request.post(FILTER_PRESET_API.update, {
      id: currentPresetId.value,
      page: FILTER_PRESET_PAGE,
      name,
      groupsLogic: groupsLogic.value,
      filterGroups: filterGroups.value,
    });
    if (res.code === 200) {
      presetSnapshot.value = filterSignature();
      await loadFilterPresets();
      ElMessage.success("更新成功");
    } else {
      ElMessage.error(res.message || "更新失败");
    }
  } catch (error) {
    ElMessage.error(error.message || "更新失败");
  }
}

async function handleFilterPresetSave(name) {
  if (!name) return;
  if (currentPresetId.value === null) {
    await createFilterPreset(name);
  } else {
    await updateFilterPreset(name);
  }
}

async function handleFilterPresetSaveAs(name) {
  if (name) await createFilterPreset(name);
}

async function handleFilterPresetDelete(preset) {
  try {
    await ElMessageBox.confirm(`确定删除筛选方案「${preset.name}」吗？`, "提示", {
      confirmButtonText: "确定",
      cancelButtonText: "取消",
      type: "warning",
    });
  } catch (error) {
    return;
  }
  try {
    const res = await request.post(FILTER_PRESET_API.delete, {
      id: preset.id,
      page: FILTER_PRESET_PAGE,
    });
    if (res.code === 200) {
      if (currentPresetId.value === preset.id) {
        currentPresetId.value = null;
        presetSnapshot.value = "";
      }
      await loadFilterPresets();
      ElMessage.success("删除成功");
    } else {
      ElMessage.error(res.message || "删除失败");
    }
  } catch (error) {
    ElMessage.error(error.message || "删除失败");
  }
}

function resetFilter() {
  filterGroups.value = [{ groupLogic: "and", conditionLogic: "and", conditions: [] }];
  groupsLogic.value = "and";
  currentPresetId.value = null;
  presetSnapshot.value = "";
  query.page = 1;
  loadList();
}

function resetQuery() {
  resetFilter();
}

function handleSelectionChange(value) {
  selected.value = value;
}

function openEdit(row) {
  form.value = row
    ? {
        id: row.id,
        name: row.name,
        description: row.description ?? "",
        sort: row.sort ?? 0,
        status: row.status ?? 1,
        remark: row.remark ?? "",
        createTime: row.createTime ?? row.create_time ?? null,
        updateTime: row.updateTime ?? row.update_time ?? null,
      }
    : createEmptyForm();
  dialogVisible.value = true;
}

function openCopy(row) {
  form.value = {
    id: null,
    name: row.name ?? "",
    description: row.description ?? "",
    sort: row.sort ?? 0,
    status: row.status ?? 1,
    remark: row.remark ?? "",
    createTime: null,
    updateTime: null,
  };
  dialogVisible.value = true;
}

function openDetail(row) {
  currentDetailRow.value = row;
  currentDetailIndex.value = rows.value.findIndex((item) => item.id === row.id);
  detailVisible.value = true;
}

function handleDetailEdit(row) {
  detailVisible.value = false;
  openEdit(row);
}

async function handleDetailDelete(row) {
  if (await onDelete(row)) {
    detailVisible.value = false;
  }
}

async function setRowStatus(row, status) {
  const res = await request.post(API.UPDATE, {
    data: { id: row.id, status },
  });
  if (res.code === 200) {
    ElMessage.success(status === 1 ? "已启用" : "已禁用");
    loadList();
  } else {
    ElMessage.error(res.message || "状态更新失败");
  }
}

async function onSave(demoData) {
  if (!demoData?.name?.trim()) {
    ElMessage.warning("请输入名称");
    return;
  }
  saving.value = true;
  try {
    const url = demoData.id ? API.UPDATE : API.CREATE;
    const res = await request.post(url, {
      data: demoData,
    });
    if (res.code === 200) {
      ElMessage.success("保存成功");
      dialogVisible.value = false;
      await loadList();
    } else {
      ElMessage.error(res.message || "保存失败");
    }
  } finally {
    saving.value = false;
  }
}

async function onDelete(row) {
  try {
    await ElMessageBox.confirm(`确认删除「${row.name}」？`, "提示", {
      confirmButtonText: "确定",
      cancelButtonText: "取消",
      type: "warning",
    });
  } catch (error) {
    return false;
  }
  try {
    const res = await request.post(API.DELETE, { data: { id: row.id } });
    if (res.code === 200) {
      ElMessage.success("删除成功");
      await loadList();
      return true;
    }
    ElMessage.error(res.message || "删除失败");
  } catch (error) {
    ElMessage.error(error.message || "删除失败");
  }
  return false;
}

async function onBatchDelete() {
  await ElMessageBox.confirm(`确认删除选中的 ${selected.value.length} 条数据？`, "提示", {
    type: "warning",
  });
  const res = await request.post(API.BATCH, { ids: selected.value.map((row) => row.id) });
  if (res.code === 200) {
    ElMessage.success("删除成功");
    loadList();
  } else {
    ElMessage.error(res.message || "删除失败");
  }
}

function openBatchEdit() {
  if (!selected.value.length) {
    ElMessage.warning("请先选择要修改的数据");
    return;
  }
  batchModifyDisplayMode.value = "dialog";
  batchModifyVisible.value = true;
}

async function onBatchUpdate({ data }) {
  const changedRows = (Array.isArray(data) ? data : []).filter(
    (row) => row && row.id !== undefined && row.id !== null,
  );
  if (!changedRows.length) {
    ElMessage.warning("没有可提交的数据");
    return;
  }
  const res = await request.post(API.BATCH_UPDATE, {
    ids: changedRows.map((row) => row.id),
    data: changedRows,
  });
  if (res.code === 200) {
    ElMessage.success(`修改成功 ${res.data?.affected ?? changedRows.length} 条数据`);
    await loadList();
    selected.value = [];
  } else {
    ElMessage.error(res.message || "批量修改失败");
  }
}

onMounted(() => {
  loadColumnSettings();
  loadSearchFieldSettings();
  loadSortRules();
  loadFilterPresets();
  loadList();
});

onUnmounted(() => {
  pageSubtitle.value = "";
});
</script>

<style scoped>
.demo-card {
  flex: 1;
  min-width: 0;
  height: 100%;
  min-height: 0;
  display: flex;
  flex-direction: column;
}

:deep(.demo-card > .el-card__header) {
  padding: 18px 24px 16px;
}

:deep(.demo-card > .el-card__body) {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  padding-bottom: 0;
  overflow: hidden;
}

/* Demo 无部门树，主卡片独立占满右侧内容区；其余布局与组织管理用户列表一致。 */
.demo-container {
  height: 100%;
  min-height: 0;
  padding: 0;
}

.demo-main {
  min-height: 0;
  padding: 0;
  overflow: hidden;
}

.el-card.demo-card {
  height: 100%;
  min-height: 0;
  display: flex;
  flex-direction: column;
  border-radius: var(--radius-card);
}

.demo-container.is-filter-open .demo-card {
  border-top-right-radius: 0;
  border-bottom-right-radius: 0;
}

:deep(.demo-card > .el-card__header) {
  flex: none;
  padding: 18px 24px 16px;
}

:deep(.demo-card > .el-card__body) {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  padding-bottom: 0;
  overflow: hidden;
}

.demo-card :deep(.main-content),
.demo-card :deep(.table-area) {
  min-height: 0;
}

.demo-card :deep(.batch-action-bar) {
  min-height: 32px;
}

.demo-container > .advanced-search-aside {
  height: 100%;
  min-height: 0;
  margin: 0;
  border-top-right-radius: var(--radius-card);
  border-bottom-right-radius: var(--radius-card);
}

@media screen and (max-width: 1200px) {
  .demo-container {
    flex-direction: column;
  }

  .demo-container.is-filter-open .demo-card {
    border-bottom-right-radius: 0;
    border-bottom-left-radius: 0;
  }

  .demo-container > .advanced-search-aside {
    width: 100% !important;
    height: 560px;
    border-top-right-radius: 0;
    border-bottom-left-radius: var(--radius-card);
  }
}
</style>
