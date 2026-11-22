-- 列表页筛选方案：按登录用户与页面隔离，仅未删除记录参与名称唯一约束。
CREATE TABLE IF NOT EXISTS x_filter_preset (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL,
    page VARCHAR(64) NOT NULL,
    name VARCHAR(64) NOT NULL,
    groups_logic VARCHAR(8) NOT NULL DEFAULT 'and',
    filter_groups JSONB NOT NULL DEFAULT '[]'::jsonb,
    create_by BIGINT DEFAULT 0,
    update_by BIGINT DEFAULT 0,
    create_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    update_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    delete_time TIMESTAMP,
    delete_by BIGINT DEFAULT 0,
    is_deleted SMALLINT NOT NULL DEFAULT 0 CHECK (is_deleted IN (0, 1)),
    remark TEXT
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_x_filter_preset_owner_name
ON x_filter_preset (user_id, page, name)
WHERE is_deleted = 0;

CREATE INDEX IF NOT EXISTS idx_x_filter_preset_owner_page
ON x_filter_preset (user_id, page, is_deleted);
