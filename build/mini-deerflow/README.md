# Mini DeerFlow · 从零搭建 AI 自媒体内容工作室

独立教学实现，Python 3.12 标准库即可运行。不需要 DeerFlow、LangChain 或 LangGraph。没有容器隔离、多租户和通用生产级调度。仅在自己的实验目录运行。

在项目根目录执行以下命令。Windows 可以用 py -3.12 替代 python3.12。

```sh
python3.12 demo.py
python3.12 studio.py
python3.12 studio.py launch.json
python3.12 -m unittest -v
```

默认模型按规则选择动作，文案用模板渲染，实验素材为虚构。主编只允许 dispatch 和 check，两位作者只能 read_brief。通过 --pause 在分稿后停止，随后执行 python3.12 studio.py --resume 运行ID，可从已验收分稿继续。SQLite 保存事件及角色级结果。更改简报、角色说明或运行模式后请新开一次。

可选 --live 使用支持 Chat Completions 的 HTTPS 服务，设置 STUDIO_BASE（例如以 /v1 结尾）、STUDIO_MODEL 和 STUDIO_KEY。会发送模型输入和简报，可能产生费用。每次只传入已授权、可分享的内容。适配器依赖模型按约定返回 JSON，未用外部模型验证。

[从第一课手写](https://michaelzhong168.github.io/deer-flow-harness/build/)

## 复核与归档

将下方的 D 换成程序打印的待审目录。初稿需由人核对来源、数字、推断与表达。检查器只核对字段、原句标记和部分数字，无法验证语义真伪。

1. 运行 `python3 review.py D`，阅读三份文字稿，再打开 D 下的 cover.html。
2. 如需修改，复制 D/draft.json 为 D/edited.json，改后执行 `python3 review.py D --revise runs/v2`，再对 runs/v2 复核。原稿保留。
3. 确认后运行 `python3 review.py D --approve 确认码`。输出 reviewed-*.zip，包含简报、结构化稿、文章、短帖、口播脚本、HTML 封面排版和复核标记。稿件保留待审水印，本地归档不等于对外发布。不要直接公开含原始简报的 ZIP。确认码是内容指纹，不是身份认证。
