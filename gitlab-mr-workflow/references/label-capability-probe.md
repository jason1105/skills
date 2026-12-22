# 标签能力判定（CE vs EE / scoped label 可用性）

> 触发：要把某仓迁到标签体系、或要用 `scope::value` 互斥标签前，先跑本文判定——scoped label 是 EE Premium 功能，CE 上 `::` 只是普通字符。

## 判定步骤（只读优先，写探针兜底）

1. **版本**：`glab api "version"`（13.11 系返回 `{"version":"13.11.x",...}`）。
2. **CE/EE 第一判据（只读）**：`glab api "license"`——**404 = CE**（EE 装同版该端点存在，无权限时应回 403 而非 404）；200 = EE 带 license。
3. **scoped 互斥实测（写探针，判定性）**：CE 判定仍存疑时做——
   a. 建两个同 scope 探针 label：`glab api "projects/<id>/labels" -X POST -f "name=zz-probe::test" -f "color=#987654"`，再建 `zz-probe::test2`；
   b. 建一次性测试 issue，先 `PUT .../issues/<iid> -f labels=zz-probe::test`，再 `-f labels=zz-probe::test,zz-probe::test2`；
   c. 回读 labels：两个共存 = **无互斥 = CE 行为**；只剩后贴的 = scoped 生效。
4. **清理**：删两个探针 label（`DELETE projects/<id>/labels -f name=<n>`）；测试 issue 13.11 API 删不掉（无 DELETE issues 端点），只能 `state_event=close` 关闭留档，标题带 `zz-` 前缀注明探针用途。

## 坑

- **`?labels=<name>` 过滤查询在 13.11 上前后不一致**（同一查询两次返回 0/1 条不同结果）：核实引用数时改为全量拉 issues 后在客户端按 label 过滤，别信单次过滤查询。
- label 改名（`PUT -f name=旧 -f new_name=新`）会**自动迁移历史关联**——DEPRECATE_ 改名不丢旧 issue/MR 上的引用，可放心挂牌。
- `PUT labels=...` 是**全量覆盖**语义，追加时要把既有 labels 拼上再提交，否则静默抹掉旧标。
