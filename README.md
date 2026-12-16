# DeerFlow · 框架开发与 AI 自媒体内容工作室

[源码精读](https://michaelzhong168.github.io/deer-flow-harness/) · [从零手写 Mini DeerFlow](https://michaelzhong168.github.io/deer-flow-harness/build/) · [AI 自媒体内容工作室](https://michaelzhong168.github.io/deer-flow-harness/learn/)

同一选题，两套实现。用 [Python 标准库实现自己的 Agent 框架](build/mini-deerflow/)，或用 [官方 DeerFlow v2.2.0 完成双人分稿、检查点取证和人工归档](learn/studio/)。两套都提供离线脚本模式和可选模型连接，不对外发布。

## 源码精读

[DeerFlow 源码快照](https://github.com/bytedance/deer-flow/tree/04f741060e6ede4c6c922c7de610deeb01deee58)

沿着一条提示词读源码。先看 Agent 主循环，再拆解多 Agent 协作、沙箱隔离与文件交付。

案例中的订单和执行情境用于讲解代码分支，数据为示例。本站是独立编写的非官方笔记。系列的编排参考了 [DeepSeek Harness 设计与实现](https://namiai.tech/deepseek-harness/)。DeerFlow 源码摘录保留[上游 MIT 许可](DEERFLOW-LICENSE.txt)。

直接打开 index.html 即可离线阅读。站内搜索在浏览器本地执行，阅读位置和主题保存在本地。GitHub Pages 使用 main 分支根目录。


## Agent-Loop · 主循环

- [01 DeerFlow 如何把一条提示词变成一次 Agent 运行？](01-send.html)
  从 thread.submit() 追到网关的 stream_run()，看消息、会话和运行为什么各有一个 ID。
- [02 请求重试会让 Agent 跑两遍吗？拆解 DeerFlow 网关的幂等机制](02-retry.html)
  同一个 Idempotency-Key，什么情况下能复用已有运行，什么情况下会触发 HTTP 409？
- [03 DeerFlow 的 Agent-Loop 如何串起模型调用和工具执行？](03-assembly.html)
  跟读 create_agent() 和 astream()，看 LangGraph 如何驱动主循环，分清模型调用次数与流事件数。
- [04 从斜杠命令到 SKILL.md，DeerFlow 如何按需加载技能？](04-skills.html)
  以 /data-analysis 为例，看中间件何时检查权限、把技能正文插在哪里，以及为什么多轮工具调用只需激活一次。
- [05 长期记忆如何进入模型上下文？Token 预算不足时会裁掉什么？](05-memory.html)
  沿着记忆提取、检索和消息裁剪三段代码，弄清为什么保存过的偏好未必出现在这一次模型请求里。
- [06 模型一边提问一边写文件，DeerFlow 如何拦截并行工具调用？](06-clarify.html)
  当 ask_clarification 和 write_file 同时出现，澄清中间件如何改写模型回复，让 Agent 停下来等用户回答？
- [07 Agent 的 SSE 事件流中断后，如何实现断线续传？](07-stream.html)
  从 astream() 追到浏览器的 Last-Event-ID，看看事件能否重放，以及出现缺口时为何要重新读取状态。
- [08 回看 DeerFlow Agent-Loop，模型输出结束，任务就成功了吗？](08-finish.html)
  串起前端、网关与执行图，跟踪 Worker 如何处理等待输入、取消请求和文件交付失败。

## Subagent · 多 Agent 协作

- [09 从单 Agent 到多 Agent，DeerFlow 如何用 task 工具分派任务？](09-delegate.html)
  对照 task 的参数和返回值，看哪些工作适合并行，子 Agent 又怎样用 ToolMessage 把结果传回主循环。
- [10 子 Agent 会继承对话吗？对比 isolated 与 snapshot 两种上下文模式](10-snapshot.html)
  跟踪父对话快照怎样变成一条背景消息，解释为什么隔离了上下文，子 Agent 仍能读到同一份文件。
- [11 子 Agent 并发超限，任务会排队还是被直接丢弃？](11-limits.html)
  用四次 task 调用算清并发上限和累计额度，区分中间件裁剪与执行器排队。
- [12 取消后台运行的子 Agent，为什么只调用 Future.cancel() 还不够？](12-cancel.html)
  拆解子 Agent 的异步执行、状态轮询和协作取消，看任务完成与超时同时发生时如何确定最终结果。
- [13 子 Agent 说「已完成」，DeerFlow 怎样用代码验收？](13-verify.html)
  拆解 acceptance_criteria 的文件检查规则，区分条件通过、条件不满足和证据不足。

## Agent Sandbox · 沙箱与交付

- [14 两个会话写入同一路径，DeerFlow 沙箱如何隔离文件？](14-workspace.html)
  沿着 write_file() 追踪虚拟路径映射、沙箱的延迟获取与释放，再看文件锁能防住哪些并发写入。
- [15 从 write_file 到 present_files，沙箱里的文件如何交付给用户？](15-delivery.html)
  跟读文件写入、artifacts 状态合并和下载接口，定位文件已生成却没出现在对话里的原因。

## 从 0 到 1 开发教程

编辑 `authoring/handbook.txt` 或 `authoring/studio.txt`，在仓库根目录运行 `python3 authoring/build.py`。原有练习保留在 learn/basics.html。

## 维护文章

在 `authoring/book.txt` 编辑正文，运行 `python3 authoring/build.py` 重新生成 HTML 和站内搜索。样式在根目录的 `style.css`。脚本使用 Python 3.10+ 标准库，现有摘录可离线构建。

每章以 `@` 开始，依次填写网址短名、标题、导读、三个步骤及侧栏短标题，字段用竖线分隔。小标题用 `#`，源码跳转用 `>`，行内源码块用 `!`，表格行用 `=`，自测用 `?`。如需增加新摘录，设置环境变量 `DEERFLOW_SRC` 指向与 `authoring/sha` 对应的 DeerFlow 源码绝对路径，文件缩写见构建脚本的 paths 映射。
