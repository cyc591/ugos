# search 产品参考（protobuf 通道）

NAS 全局搜索命令组，按文件名（标题）搜索文件与目录，走 protobuf 开放 CLI 通道
（`/ugreen/opencli/v1/ugreen.search.grpc/search.Search/{method}`），请求与响应都是 pb 编码。

socket 是 `ugreen.search.grpc`，与其他产品都不同，访问令牌需要单独授予这些方法的权限节点。
结果只包含当前用户可读的文件与目录，回收站与文件管理器隐藏的路径不会出现。

## 命令索引

| 命令 | pb_method | 说明 |
|------|-----------|------|
| [`search title [QUERY]`](#search-title) | `CreateTitleStreamTask` → `GetTitleTaskResults` → `RemoveTitleTask` | 搜索并返回排序后的第一页 |
| [`search results TASK_ID`](#search-results) | `GetTitleTaskResults` | 分页取结果 |
| `search cancel TASK_ID` | `CancelTitleTask` | 取消仍在搜索的任务，保留已搜到的结果；任务已删除时 NotFound |
| `search rm TASK_ID` | `RemoveTitleTask` | 删除任务及结果（不动任何文件） |

## Agent 规范

1. 始终加 `--format json`；给人看时才用 `--format table`
2. 尽量用 `--path` 限定范围，需要子文件夹时加 `-R`（默认只搜所选文件夹本身）
3. 枚举参数只接受小写短名：`--class dir|doc|image|video|audio|archive|other|app|help|content-doc`，
   `--sort-by class|accessed|name|size|modified|created|dir-first`，`--order asc|desc`
4. 取完结果记得 `search rm`；`search title` 在结果一页取完时会自动删除任务，以 `data.task_removed` 为准
5. 不要用 `--stream` 的结果当完整结果——流里可能缺批次
6. **两个命令的 `data` 形状不同**：`search title` 的条目在 `data.results.ordered_items[]`，
   `search results` 的条目直接在 `data.ordered_items[]`（没有 `results` 这一层）。两边通用的取法：
   `(.data.results // .data).ordered_items[]`。翻页见 [翻页循环](#翻页循环)

## search title

```bash
unc search title report --path /volume1/docs -R --format json
unc search title --path /volume1 -R --class video --min-size 1G --sort-by size --order desc --limit 20 --format json
unc search title 发票 --path /home/alice -R --suffix pdf --modified-from 1767225600 --format json
unc search title --path /volume1 -R --tag-id 3 --format json     # 按标签找；tag_id 来自 unc file tag list
```

输出（还有下一页时）：

```json
{"success": true, "action": "/search.Search/CreateTitleStreamTask",
 "data": {"task_id": "…", "status": "TASK_STATUS_COMPLETED",
          "results": {"total_count": "137", "ordered_items": [{"file_path": "/volume1/docs/report.pdf",
                      "file_name": "report.pdf", "file_class": "FILE_CLASS_CODE_DOC", "file_size": "2048",
                      "modified_time": "1767100000", "…": "…"}], "finish_at": "1767225600"},
          "next_offset": 100, "task_removed": false}}
```

- 条目包在 `data.results` 里；`next_offset`、`task_removed` 在 `data` 这一层，与 `results` 平级
- 一页就取完时没有 `next_offset`，`task_removed: true`；0 条结果时是 `"total_count": "0"`、`"ordered_items": []`
- 没有 `searched_total_count` 字段，总数只看 `results.total_count`

取值：

```bash
unc search title report --path /volume1 -R --format json | jq -r '.data.results.ordered_items[].file_path'
```

- 命令会等搜索结束才返回。不带关键字、范围很大时可能要几分钟以上：**先缩小 `--path` 或加关键字**；
  需要上限时加 `--stream-timeout 秒`，超时会**取消**任务，但已搜到的结果仍可用 `search results` 读
- `--path` 必须是绝对路径：相对路径不会报错，只会返回 0 条结果
- 有 `next_offset`：还有下一页，任务被保留；用 `search results <task_id> --offset <next_offset>` 继续。
  `search results` 的输出同样带 `next_offset`，一直跟着它取，**没有这个键就是取完了**
- 任务是否已删除看 `data.task_removed`：带 `--keep`、或自动删除失败（原因在 `warnings`）时，没有 `next_offset`
  任务也还在，用完要 `search rm`
- `total_count`、`file_size`、各时间字段是字符串（int64），`next_offset` 是数字；比较前先 `tonumber`
  ——jq 里数字永远小于字符串，`.data.next_offset < .data.total_count` 恒为真
- `file_class` 输出的是完整枚举名，与 `--class` 的短名不同，回填筛选参数时要换成短名：
  `FILE_CLASS_CODE_DIR`→`dir`、`_DOC`→`doc`、`_IMG`→`image`、`_VIDEO`→`video`、`_AUDIO`→`audio`、
  `_COMPRESSED_FILE`→`archive`、`_OTHER`→`other`、`_APP`→`app`、`_HELP`→`help`、`_DOC_FROM_CONTENT_SEARCH`→`content-doc`
- `status` 为 `TASK_STATUS_FAILED`、超过 `--stream-timeout` 或被中断时命令失败（`success: false`）。
  **task_id 只出现在 `error` 文本里**（信封的 `path` 是搜索关键字，不带关键字时没有 `path`；都不是 task_id），已搜到的结果仍可用
  `search results <task_id>` 查
- `--class` 与 `--exclude-class` 不能同时用；大小、时间的下限不能大于上限（本地直接报错）

`--stream --format json` 是第三种形状：无序条目在信封顶层的 `entries[]`（0 条时没有这个键），task_id 在顶层 `task_id`，没有 `data`。
`--stream --format raw` 时 stdout 只有结果行（每行一条），task_id 写在 stderr 的 `task_id: …` 行里；
要在搜索中途取消，用这个 id 执行 `unc search cancel <task_id>`。

`search cancel` 只在任务**还存在**时幂等：仍在保留期内的已结束任务（带 `--keep`、或还有下一页）取消回
`success: true`，状态不变；但 `search title` 取完结果后任务已自动删除（`data.task_removed: true`），
这时 cancel 回 `NotFound`（`任务不存在`）——搜索已经结束，不需要取消，也不要当成失败重试。

## search results

```bash
unc search results <task_id> --offset 100 --limit 100 --sort-by name --format json
```

输出：

```json
{"success": true, "action": "/search.Search/GetTitleTaskResults",
 "data": {"total_count": "137", "ordered_items": [{"file_path": "…", "file_name": "…", "…": "…"}],
          "finish_at": "1767225600", "next_offset": 200}}
```

- **`data` 本身就是结果页，没有 `results` 包装层**：条目是 `.data.ordered_items[]`。照搬 `search title` 的
  `.data.results.ordered_items` 在这里拿到的是 null——jq 报 `Cannot iterate over null`，
  Python 的 `.get()` 链则静默得到空列表，翻页照样能翻到底，每页却都是 0 条
- 不回显 `task_id`、`status`、`task_removed`，task_id 用自己传进去的
- `data.next_offset` 是下一页的 `--offset`，与 `search title` 一致；**没有 `next_offset` 才是取完了**
- 要带上与 `search title` 相同的 `--sort-by` / `--order`：不带就回到默认的按名称升序，页与页之间会重叠或漏项
- 任务还在搜索（没有 `finish_at`）时总会给出 `next_offset`，可能就等于本页末尾、暂时没有新结果：稍后再取，不要连续空转
- 有 `finish_at` 表示任务已结束，再看 `error`：没有即成功，`TASK_ERROR_CODE_CANCELLED` 表示被取消。
  这两个键没有值时整个键都不出现，不会输出成 `null`
- `total_count` 会变：任务还在搜索时会增长，取结果时剔除已删除或无权读取的项后会变小。
  **不要拿它判断是否取完，也不要用它核对最终条数**，结束只看 `next_offset`
- 每次调用都会把任务的 30 分钟保留期重新计时；任务不存在（已删除、已过期、NAS 重启）报 `任务不存在`

## 翻页循环

`search title` 和 `search results` 共用同一个 `next_offset` 循环，但条目路径不同，取条目统一用
`(.data.results // .data).ordered_items[]`：

```bash
opts=(--sort-by name --limit 500 --format json)   # title 与 results 用同一套排序；结果多时调大 --limit
out=$(unc search title report --path /volume1 -R "${opts[@]}") || { echo "$out"; exit 1; }
task=$(jq -r '.data.task_id' <<<"$out")
removed=$(jq -r '.data.task_removed' <<<"$out")
while :; do
  jq -r '(.data.results // .data).ordered_items[].file_path' <<<"$out"
  next=$(jq -r '.data.next_offset // empty' <<<"$out")
  [ -n "$next" ] || break
  out=$(unc search results "$task" --offset "$next" "${opts[@]}") || { echo "$out"; exit 1; }
done
[ "$removed" = true ] || unc search rm "$task" --format json >/dev/null
```

- 结果上万条时调大 `--limit` 减少调用次数（500 条一页实测可用）。访问令牌有每分钟请求额度，连续调用可能报
  「请求额度或在途并发已满」（网关 429 `rate_limited`），这时等几秒再用**同一个** `--offset` 重试，不要跳页
- 任务还在搜索（没有 `finish_at`）时，`next_offset` 可能就等于本页末尾、暂时没有新结果，要等一会儿再取，不要原地空转

## 错误处理

| 报错 | 含义 | 该怎么做 |
|------|------|----------|
| `PermissionDenied`（访问令牌未授权该方法） | 令牌没有该方法的权限节点 | 把报错里的方法名转告用户，请他在 NAS 上新建一个授予了对应权限节点的访问令牌后重新连接（令牌创建后权限不可修改）；不要换命令绕过 |
| `任务不存在: <task_id>` | 任务已删除或过期；`search title` 输出 `task_removed: true` 后对它 `cancel` / `results` / `rm` 都是这个 | 搜索已结束、结果已取完时无需处理；要再取结果才重新 `search title` |
| `TASK_ERROR_CODE_CANCELLED` | 被取消（cancel、断开或超时） | 需要完整结果时重新搜索 |
| `InvalidArgument` | 参数不合法 | 检查参数；CLI 已在本地拦掉了 IDL 写明的情况 |
