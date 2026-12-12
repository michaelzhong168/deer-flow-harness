# DeerFlow 源码精读

[在线阅读](https://michaelzhong168.github.io/deer-flow-harness/) · [DeerFlow 源码快照](https://github.com/bytedance/deer-flow/tree/04f741060e6ede4c6c922c7de610deeb01deee58)

从上传订单表到下载分析报告，沿着一次请求，读懂 DeerFlow 的主循环、子智能体与沙箱。

案例中的订单和执行情境用于讲解代码分支，数据为示例。本站是独立编写的非官方笔记。系列的编排参考了 [DeepSeek Harness 设计与实现](https://namiai.tech/deepseek-harness/)。DeerFlow 源码摘录保留[上游 MIT 许可](DEERFLOW-LICENSE.txt)。

直接打开 index.html 即可离线阅读。站内搜索在浏览器本地执行，阅读位置和主题保存在本地。GitHub Pages 使用 main 分支根目录。

- [01 按下发送，订单表和问题走的是同一条路吗？](01-send.html)
- [02 网络抖了一下，重试会生成两份报告吗？](02-retry.html)
- [03 主循环藏在哪一行代码里？](03-assembly.html)
- [04 输入 /data-analysis，谁把技能送进模型？](04-skills.html)
- [05 为什么模型记得偏好，却漏掉上周的对话？](05-memory.html)
- [06 一边问你，一边写报告，谁能让它先停下？](06-clarify.html)
- [07 页面断线以后，能从最后一个字接着读吗？](07-stream.html)
- [08 最后一个字出来了，这次运行就算成功了吗？](08-finish.html)
- [09 什么时候值得把工作交给子智能体？](09-delegate.html)
- [10 子智能体能看到你之前说过的话吗？](10-snapshot.html)
- [11 明明派了四个任务，为什么只跑了一个？](11-limits.html)
- [12 点击停止后，后台的子任务会立刻消失吗？](12-cancel.html)
- [13 子任务说“完成了”，主智能体凭什么相信？](13-verify.html)
- [14 同一条虚拟路径，为什么能指向不同的文件？](14-workspace.html)
- [15 文件写好了，为什么页面里还看不到？](15-delivery.html)

## 维护文章

在 `authoring/book.txt` 编辑正文，运行 `python3 authoring/build.py` 重新生成 HTML 和站内搜索。样式在根目录的 `style.css`。脚本使用 Python 3.10+ 标准库，现有摘录可离线构建。

每章以 `@` 开始，字段用竖线分隔。小标题用 `#`，源码跳转用 `>`，行内源码块用 `!`，表格行用 `=`，自测用 `?`。如需增加新摘录，设置环境变量 `DEERFLOW_SRC` 指向与 `authoring/sha` 对应的 DeerFlow 源码绝对路径，文件缩写见构建脚本的 paths 映射。
