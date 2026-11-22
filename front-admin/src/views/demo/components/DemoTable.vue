<template>
  <div class="demo-data-table">
    <el-table
      ref="tableRef"
      :data="tableData"
      class="admin-table"
      v-loading="loading"
      row-key="id"
      height="100%"
      border
      @selection-change="handleSelectionChange"
      @row-dblclick="handleRowDblclick"
    >
      <el-table-column type="selection" width="40" resizable />

      <template v-for="field in sortedVisibleFields" :key="field.value">
        <el-table-column
          :prop="field.value"
          :label="field.label"
          resizable
          :min-width="field.width"
          :fixed="field.fixed || false"
        >
          <template #header>
            <div class="col-header">
              <span class="col-header-label">{{ field.label }}</span>
              <el-popover
                v-model:visible="headerMenuVisible[field.value]"
                trigger="click"
                placement="bottom-start"
                :width="220"
                popper-class="col-header-menu-popper"
              >
                <template #reference>
                  <span
                    class="col-header-menu-trigger"
                    :class="{ 'has-state': !!headerStateMap[field.value] }"
                    title="列操作"
                    @click.stop="onHeaderMenuTrigger(field.value)"
                  >
                    <el-icon
                      v-if="headerStateMap[field.value] === 'asc'"
                      class="col-header-menu-sort"
                    >
                      <SortUp />
                    </el-icon>
                    <el-icon
                      v-else-if="headerStateMap[field.value] === 'desc'"
                      class="col-header-menu-sort"
                    >
                      <SortDown />
                    </el-icon>
                    <el-icon
                      v-else-if="headerStateMap[field.value] === 'filter'"
                      class="col-header-menu-sort"
                    >
                      <Filter />
                    </el-icon>
                    <span
                      v-else-if="headerStateMap[field.value] === 'filter-asc'"
                      class="col-header-menu-sort col-header-menu-sort--combo"
                    >
                      <el-icon>
                        <Filter />
                      </el-icon>
                      <el-icon class="col-header-menu-sort-arrow">
                        <CaretTop />
                      </el-icon>
                    </span>
                    <span
                      v-else-if="headerStateMap[field.value] === 'filter-desc'"
                      class="col-header-menu-sort col-header-menu-sort--combo"
                    >
                      <el-icon>
                        <Filter />
                      </el-icon>
                      <el-icon class="col-header-menu-sort-arrow">
                        <CaretBottom />
                      </el-icon>
                    </span>
                    <el-icon class="col-header-menu-btn">
                      <MoreFilled />
                    </el-icon>
                  </span>
                </template>

                <div class="col-header-menu">
                  <template v-if="dbFieldOf(field.value)">
                    <div
                      class="col-header-menu-item"
                      :class="{
                        'is-checked': getSortDirection(field.value) === 'asc',
                      }"
                      @click="onHeaderSort(field.value, 'asc')"
                    >
                      <el-icon><SortUp /></el-icon>
                      <span>升序</span>
                      <el-icon
                        v-if="getSortDirection(field.value) === 'asc'"
                        class="col-header-menu-check"
                      >
                        <Check />
                      </el-icon>
                    </div>
                    <div
                      class="col-header-menu-item"
                      :class="{
                        'is-checked': getSortDirection(field.value) === 'desc',
                      }"
                      @click="onHeaderSort(field.value, 'desc')"
                    >
                      <el-icon><SortDown /></el-icon>
                      <span>降序</span>
                      <el-icon
                        v-if="getSortDirection(field.value) === 'desc'"
                        class="col-header-menu-check"
                      >
                        <Check />
                      </el-icon>
                    </div>
                    <div class="col-header-menu-divider"></div>
                  </template>

                  <div
                    class="col-header-menu-item"
                    :class="{ 'is-checked': isFrozen(field.value) }"
                    @click="onHeaderFreeze(field.value)"
                  >
                    <el-icon><Lock /></el-icon>
                    <span>冻结列</span>
                    <el-icon
                      v-if="isFrozen(field.value)"
                      class="col-header-menu-check"
                    >
                      <Check />
                    </el-icon>
                  </div>
                  <div
                    class="col-header-menu-item"
                    @click="onHeaderHide(field.value)"
                  >
                    <el-icon><Hide /></el-icon>
                    <span>隐藏此列</span>
                  </div>

                  <template v-if="dbFieldOf(field.value)">
                    <div class="col-header-menu-divider"></div>
                    <div class="col-header-menu-filter">
                      <div class="col-header-menu-filter-head">
                        <el-icon class="col-header-menu-filter-icon">
                          <Filter />
                        </el-icon>
                        <span class="col-header-menu-filter-title">筛选</span>
                        <el-select
                          v-model="filterOperator"
                          class="col-header-menu-filter-operator"
                          :teleported="false"
                        >
                          <template v-if="isOptionFilter">
                            <el-option label="包含任一" value="in" />
                            <el-option label="为空" value="is_null" />
                            <el-option label="不为空" value="is_not_null" />
                          </template>
                          <template v-else>
                            <el-option label="等于" value="eq" />
                            <el-option label="不等于" value="ne" />
                            <el-option label="包含" value="contains" />
                            <el-option label="不包含" value="not_contains" />
                            <el-option label="大于" value="gt" />
                            <el-option label="小于" value="lt" />
                            <el-option label="大于等于" value="gte" />
                            <el-option label="小于等于" value="lte" />
                            <el-option label="为空" value="is_null" />
                            <el-option label="不为空" value="is_not_null" />
                          </template>
                        </el-select>
                      </div>
                      <el-select
                        v-if="!isNoValueOperator && isOptionFilter"
                        v-model="filterValue"
                        multiple
                        collapse-tags
                        clearable
                        placeholder="请选择"
                        class="col-header-menu-filter-value"
                        :teleported="false"
                      >
                        <el-option
                          v-for="option in activeFilterOptions"
                          :key="option.value"
                          :label="option.label"
                          :value="option.value"
                        />
                      </el-select>
                      <el-input
                        v-else-if="!isNoValueOperator"
                        v-model="filterValue"
                        clearable
                        class="col-header-menu-filter-value"
                        placeholder="请输入筛选值"
                      />
                      <el-button
                        type="primary"
                        class="col-header-menu-filter-btn"
                        @click="onHeaderFilter(field.value)"
                      >
                        筛选
                      </el-button>
                    </div>
                  </template>
                </div>
              </el-popover>
            </div>
          </template>

          <template #default="{ row }">
            <el-tag
              v-if="field.value === 'status'"
              :type="row.status === 1 ? 'success' : 'danger'"
            >
              {{ row.status === 1 ? "启用" : "禁用" }}
            </el-tag>
            <template
              v-else-if="
                field.value === 'createTime' || field.value === 'updateTime'
              "
            >
              <span :title="formatDate(row[field.value])">
                {{ formatRelativeTime(row[field.value]) }}
              </span>
            </template>
            <span v-else class="cell-text">{{ row[field.value] ?? "-" }}</span>
          </template>
        </el-table-column>
      </template>

      <el-table-column label="操作" width="120" fixed="right">
        <template #header>
          <span>操作&nbsp;</span>
          <el-link
            underline="never"
            title="字段设置"
            @click="emit('fieldSettings')"
          >
            <el-icon><Setting /></el-icon>
          </el-link>
        </template>
        <template #default="{ row }">
          <div class="cell-actions">
            <el-link
              v-if="canUpdate"
              type="primary"
              title="编辑"
              underline="never"
              @click="emit('edit', row)"
            >
              <el-icon><Edit /></el-icon>
            </el-link>
            <el-link
              v-if="canDelete"
              type="danger"
              title="删除"
              underline="never"
              @click="emit('delete', row)"
            >
              <el-icon><Delete /></el-icon>
            </el-link>
            <el-dropdown trigger="click" class="action-dropdown">
              <span class="el-dropdown-link">
                <i class="iconfont x-gengduo"></i>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item
                    v-if="canCreate"
                    @click="emit('copy', row)"
                  >
                    复制
                  </el-dropdown-item>
                  <el-dropdown-item
                    v-if="canUpdate && row.status !== 1"
                    @click="emit('enable', row)"
                  >
                    启用
                  </el-dropdown-item>
                  <el-dropdown-item
                    v-if="canUpdate && row.status === 1"
                    @click="emit('disable', row)"
                  >
                    禁用
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      :current-page="localCurrentPage"
      :page-size="localPageSize"
      :total="total"
      :page-sizes="[20, 50, 100]"
      layout="total, sizes, prev, pager, next, jumper"
      class="pagination-wrapper"
      @size-change="handleSizeChange"
      @current-change="handleCurrentChange"
    />
  </div>
</template>

<script setup>
import { computed, reactive, ref, watch } from "vue";
import {
  CaretBottom,
  CaretTop,
  Check,
  Delete,
  Edit,
  Filter,
  Hide,
  Lock,
  MoreFilled,
  Setting,
  SortDown,
  SortUp,
} from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";

const props = defineProps({
  tableData: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  currentPage: { type: Number, default: 1 },
  pageSize: { type: Number, default: 20 },
  total: { type: Number, default: 0 },
  visibleFields: { type: Array, required: true, default: () => [] },
  fieldConfig: { type: Array, required: true, default: () => [] },
  sortRules: { type: Array, required: true, default: () => [] },
  filterGroups: { type: Array, default: () => [] },
  filterOptions: { type: Object, default: () => ({}) },
  headerDbFieldMap: { type: Object, default: () => ({}) },
  canCreate: { type: Boolean, default: false },
  canUpdate: { type: Boolean, default: false },
  canDelete: { type: Boolean, default: false },
});

const emit = defineEmits([
  "selectionChange",
  "rowDblclick",
  "edit",
  "delete",
  "copy",
  "enable",
  "disable",
  "fieldSettings",
  "sizeChange",
  "currentChange",
  "headerSort",
  "headerFreeze",
  "headerHide",
  "headerFilter",
]);

const tableRef = ref(null);
const localCurrentPage = ref(props.currentPage);
const localPageSize = ref(props.pageSize);
const headerMenuVisible = reactive({});
const filterOperator = ref("eq");
const filterValue = ref("");
const activeFilterField = ref("");

const sortedVisibleFields = computed(() =>
  props.fieldConfig.filter((item) =>
    props.visibleFields.includes(item.value),
  ),
);

const dbFieldOf = (fieldValue) => props.headerDbFieldMap?.[fieldValue] || "";
const optionsOf = (fieldValue) => props.filterOptions?.[fieldValue] || [];
const isOptionFilter = computed(
  () => optionsOf(activeFilterField.value).length > 0,
);
const activeFilterOptions = computed(() =>
  optionsOf(activeFilterField.value),
);

const getSortDirection = (fieldValue) => {
  const dbField = dbFieldOf(fieldValue);
  if (!dbField) return "";
  const rule = (props.sortRules || []).find((item) => item.field === dbField);
  return rule?.direction || "";
};

const getFieldCondition = (fieldValue) => {
  const dbField = dbFieldOf(fieldValue);
  if (!dbField) return null;
  for (const group of props.filterGroups || []) {
    const condition = (group.conditions || []).find(
      (item) => item.field === dbField,
    );
    if (condition) return condition;
  }
  return null;
};

const hasFieldFilter = (fieldValue) => {
  const condition = getFieldCondition(fieldValue);
  if (!condition) return false;
  if (["is_null", "is_not_null"].includes(condition.operator)) return true;
  if (Array.isArray(condition.value)) return condition.value.length > 0;
  return String(condition.value ?? "").trim() !== "";
};

const isNoValueOperator = computed(() =>
  ["is_null", "is_not_null"].includes(filterOperator.value),
);

const headerStateMap = computed(() => {
  const map = {};
  props.fieldConfig.forEach((column) => {
    const direction = getSortDirection(column.value);
    const filtered = hasFieldFilter(column.value);
    if (direction && filtered) map[column.value] = `filter-${direction}`;
    else if (filtered) map[column.value] = "filter";
    else map[column.value] = direction;
  });
  return map;
});

const onHeaderMenuTrigger = (fieldValue) => {
  Object.keys(headerMenuVisible).forEach((key) => {
    if (key !== fieldValue) headerMenuVisible[key] = false;
  });
  activeFilterField.value = fieldValue;
  const condition = getFieldCondition(fieldValue);
  const options = optionsOf(fieldValue);
  if (options.length) {
    const rawValues = Array.isArray(condition?.value)
      ? condition.value
      : condition?.value === null || condition?.value === undefined
        ? []
        : [condition.value];
    filterValue.value = options
      .filter((option) =>
        rawValues.some((value) => String(value) === String(option.value)),
      )
      .map((option) => option.value);
    filterOperator.value = ["in", "is_null", "is_not_null"].includes(
      condition?.operator,
    )
      ? condition.operator
      : "in";
    return;
  }
  filterOperator.value = condition?.operator || "eq";
  filterValue.value =
    condition && !["is_null", "is_not_null"].includes(condition.operator)
      ? String(condition.value ?? "")
      : "";
};

const closeHeaderMenu = (fieldValue) => {
  headerMenuVisible[fieldValue] = false;
};

const isFrozen = (fieldValue) =>
  Boolean(
    props.fieldConfig.find((item) => item.value === fieldValue)?.fixed,
  );

const onHeaderSort = (fieldValue, direction) => {
  const isSame = getSortDirection(fieldValue) === direction;
  emit("headerSort", fieldValue, isSame ? "" : direction);
  closeHeaderMenu(fieldValue);
};

const onHeaderFreeze = (fieldValue) => {
  emit("headerFreeze", fieldValue);
  closeHeaderMenu(fieldValue);
};

const onHeaderHide = (fieldValue) => {
  emit("headerHide", fieldValue);
  closeHeaderMenu(fieldValue);
};

const onHeaderFilter = (fieldValue) => {
  const operator = filterOperator.value;
  const noValue = isNoValueOperator.value;
  const options = optionsOf(fieldValue);
  const optionField = options.length > 0;
  const raw = optionField
    ? (Array.isArray(filterValue.value) ? filterValue.value : [])
    : String(filterValue.value ?? "").trim();
  const isEmpty = optionField ? raw.length === 0 : raw === "";
  if (!noValue && isEmpty && !hasFieldFilter(fieldValue)) {
    ElMessage.warning("请输入筛选值");
    return;
  }
  const value = noValue
    ? null
    : optionField
      ? raw.map(
          (value) =>
            options.find(
              (option) => String(option.value) === String(value),
            )?.value ?? value,
        )
      : raw;
  emit("headerFilter", {
    field: fieldValue,
    operator,
    value,
  });
  closeHeaderMenu(fieldValue);
};

const formatDate = (date) => {
  if (!date) return "-";
  const value = new Date(date);
  if (Number.isNaN(value.getTime())) return String(date);
  const year = value.getFullYear();
  const month = String(value.getMonth() + 1).padStart(2, "0");
  const day = String(value.getDate()).padStart(2, "0");
  const hours = String(value.getHours()).padStart(2, "0");
  const minutes = String(value.getMinutes()).padStart(2, "0");
  return `${year}-${month}-${day} ${hours}:${minutes}`;
};

const formatRelativeTime = (date) => {
  if (!date) return "-";
  const value = new Date(date);
  if (Number.isNaN(value.getTime())) return String(date);
  const diff = Date.now() - value.getTime();
  const seconds = Math.floor(diff / 1000);
  const minutes = Math.floor(seconds / 60);
  const hours = Math.floor(minutes / 60);
  const days = Math.floor(hours / 24);
  const months = Math.floor(days / 30);
  const years = Math.floor(days / 365);

  if (seconds < 60) return "刚刚";
  if (minutes < 60) return `${minutes}分钟前`;
  if (hours < 24) return `${hours}小时前`;
  if (days < 30) return `${days}天前`;
  if (months < 12) return `${months}个月前`;
  return `${years}年前`;
};

const handleSelectionChange = (selection) => {
  emit("selectionChange", selection);
};

const handleRowDblclick = (row) => {
  emit("rowDblclick", row);
};

const handleSizeChange = (size) => {
  localPageSize.value = size;
  emit("sizeChange", size);
};

const handleCurrentChange = (current) => {
  localCurrentPage.value = current;
  emit("currentChange", current);
};

watch(
  () => props.currentPage,
  (value) => {
    localCurrentPage.value = value;
  },
);

watch(
  () => props.pageSize,
  (value) => {
    localPageSize.value = value;
  },
);
</script>

<style scoped>
.demo-data-table {
  width: 100%;
  height: 100%;
  min-height: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
}

.demo-data-table :deep(.el-table) {
  flex: 1;
  min-height: 0;
  width: 100%;
}

.demo-data-table :deep(th .cell) {
  white-space: nowrap;
}

.cell-text {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cell-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.action-dropdown {
  cursor: pointer;
}

.pagination-wrapper {
  flex: 0 0 48px;
  margin-top: 0;
  justify-content: flex-end;
  display: flex;
}

.col-header {
  display: flex;
  align-items: center;
  width: 100%;
}

.col-header-label {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.col-header-menu-trigger {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex: none;
  width: 16px;
  height: 16px;
  margin-left: 4px;
  margin-right: -8px;
  cursor: pointer;
}

.col-header-menu-sort {
  display: none;
  align-items: center;
  justify-content: center;
  color: var(--td-text-color-primary, #303133);
}

.col-header-menu-trigger.has-state .col-header-menu-sort {
  display: inline-flex;
}

.col-header-menu-sort--combo {
  align-items: center;
  gap: 1px;
}

.col-header-menu-trigger:has(.col-header-menu-sort--combo) {
  width: 22px;
}

.col-header-menu-sort--combo > .el-icon:first-child {
  font-size: 12px;
}

.col-header-menu-sort-arrow {
  font-size: 9px;
  transform: scaleY(1.6);
}

.col-header-menu-btn {
  display: none;
  cursor: pointer;
  color: var(--td-text-color-placeholder, #909399);
  transform: rotate(90deg);
}

.col-header:hover .col-header-menu-btn {
  display: inline-flex;
  color: var(--td-text-color-brand, #409eff);
}

.col-header:hover .col-header-menu-trigger.has-state .col-header-menu-btn {
  display: none;
}

.col-header-menu {
  display: flex;
  flex-direction: column;
}

.col-header-menu-item {
  display: flex;
  align-items: center;
  gap: 8px;
  height: 32px;
  padding: 0 6px;
  border-radius: 4px;
  cursor: pointer;
  color: var(--td-text-color-primary, #303133);
  transition: background-color 0.15s;
}

.col-header-menu-item:hover {
  background-color: var(--td-bg-color-container-hover, #f5f7fa);
}

.col-header-menu-item.is-checked {
  color: var(--td-text-color-brand, #409eff);
}

.col-header-menu-check {
  margin-left: auto;
}

.col-header-menu-divider {
  height: 1px;
  margin: 4px 0;
  background-color: var(--td-component-stroke, #ebeef5);
}

.col-header-menu-filter {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 2px 6px 6px;
}

.col-header-menu-filter-head {
  display: flex;
  align-items: center;
  gap: 4px;
}

.col-header-menu-filter-icon {
  font-size: 14px;
  color: var(--td-text-color-secondary, #909399);
}

.col-header-menu-filter-title {
  color: var(--td-text-color-secondary, #909399);
  white-space: nowrap;
}

.col-header-menu-filter-operator {
  width: 120px;
  margin-left: 4px;
}

.col-header-menu-filter-operator :deep(.el-select__wrapper) {
  padding: 0;
  min-height: 32px;
  background-color: transparent !important;
  box-shadow: none !important;
}

.col-header-menu-filter-operator :deep(.el-select__selected-item),
.col-header-menu-filter-operator :deep(.el-select__placeholder) {
  font-weight: 500;
  color: var(--td-text-color-brand, #409eff);
}

.col-header-menu-filter-value {
  width: 100%;
}

.col-header-menu-filter-btn {
  width: 100%;
}
</style>
