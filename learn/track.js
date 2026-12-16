const book=[{"no": "01", "title": "用 LangGraph 搭建七个 Agent 的编辑部，一句需求如何变成整套发布素材？", "desc": "从 DeerFlow 的任务分工出发，跑通调研、策划、创作、复核与人工交付，在本地打开第一期样稿。", "url": "01-start.html", "words": "七个 Agent 的分工  先打开一份完整的交付包  在首页的交付预览里选“AI 编辑部”，下载本期样稿。先翻 research.md，再读 article.md，最后打开 covers/wide.png。同一个标题从草稿一路走到了封面。再打开 publish/douyin.md，视频简介有自己的写法。  这期虚构案例讨论一个编辑问题。试编了 36 份草稿，有 9 份改过标题。能据此写出“模型写错了四分之一”吗？带着这个问题跑一遍流程，第九章会看到程序能发现什么，又会漏掉什么。  下载第一期样稿 · AI 写完了，谁来按发布键？ ↗  用 Python 3.12 在本机启动工作室  点击“下载项目”，解压并进入带 studio.py 的目录。以下为 macOS 或 Linux 命令。Windows 的启动方法和中文字体配置见 README。首次安装需要联网。安装完成后，直接 start 用虚构材料和模板运行，LangGraph 的调度、LangChain 的工具调用、绘图和文件写入都会执行。    终端   换行  复制     python3.12 -m venv .venv\nsource .venv/bin/activate\npython -m pip install -r requirements.txt\npython studio.py start    记下终端输出的任务 ID 和 v1 目录。这个目录里有 22 个待审文件，包含三张 PNG 和四份平台稿。此时还没有批准记录。页面上的样稿也停在这一步。  读懂七个角色和一条人工确认路径  参考 DeerFlow 将复杂任务拆给不同执行者的做法。我们在 StateGraph 里固定分工，每个角色通过 LangChain 接收自己的材料。编辑确认单独放在图的末端。运行不需要安装 DeerFlow。     角色  拿到什么  交给下一步    Research 调研  需求与时间窗  候选、来源与疑点    Planner 策划  选题、事实和读者  切入点与文章大纲    Writer 图文  同一份策划  长文与短帖    Video 分镜  同一份策划  六段镜头与口播    Designer 设计  同一份策划  配色与插图指令    Publisher 渠道编辑  三路创作结果  四个平台的文案    Reviewer 审校  整套文案和原材料  疑点与复核建议       workflow.py · 111-   换行  复制     def build(saver):\n    graph = StateGraph(StudioState)\n    for node in (research, planner, writer, video, designer, publisher, reviewer,\n                 preview, editorial, revise, archive):\n        graph.add_node(node)\n    graph.add_edge(START, &quot;research&quot;)\n    graph.add_edge(&quot;research&quot;, &quot;planner&quot;)\n    branches = [&quot;writer&quot;, &quot;video&quot;, &quot;designer&quot;]\n    for branch in branches:\n        graph.add_edge(&quot;planner&quot;, branch)\n    graph.add_edge(branches, &quot;publisher&quot;)\n    graph.add_edge(&quot;publisher&quot;, &quot;reviewer&quot;)\n    graph.add_edge(&quot;reviewer&quot;, &quot;preview&quot;)\n    graph.add_edge(&quot;preview&quot;, &quot;editorial&quot;)\n    graph.add_conditional_edges(&quot;editorial&quot;, lambda s: s[&quot;decision&quot;][&quot;action&quot;],\n                                {&quot;revise&quot;: &quot;revise&quot;, &quot;approve&quot;: &quot;archive&quot;})\n    graph.add_edge(&quot;revise&quot;, &quot;reviewer&quot;)\n    graph.add_edge(&quot;archive&quot;, END)\n    return graph.compile(checkpointer=saver)    读这张图先找两处。三条创作分支在哪儿汇合？退修以后哪几个角色还会再运行？第一个答案决定谁能拿到完整的稿子，第二个答案关系到下一次模型调用的费用。  架构参考 · DeerFlow ↗   验收标准 不需要 API 密钥就能进入待审状态。可以在 v1 中打开调研、文章、视频脚本、PNG 和平台稿，并区分演练内容与真实公开线索。    排查与思考 打开网页就能实时调研吗？  网页用于阅读、运行结果预览和下载。联网调研在你自己的 Python 进程中执行，密钥留在本机。第二章会单独开启公开检索。  "}, {"no": "02", "title": "Research Agent 怎么选热点？用 Hacker News、RSS 和时间衰减给候选排序", "desc": "从一句请求提取关键词，过滤过期内容、去掉重复链接，读懂相关性、时效和讨论分。", "url": "02-brief.html", "words": "Research 热点调研  把自然语言变成一组可检查的查询条件  下面的命令使用公开检索，不需要模型密钥。项目向 Hacker News 搜索接口提交关键词，同时读取 TechCrunch AI、OpenAI 和 Hugging Face 的订阅源。这里只覆盖这组来源。英文科技词通常更容易命中。    终端   换行  复制     python studio.py start &quot;调研最近一周 AI Agent 领域的热点，选择最值得传播的选题，制作一套自媒体发布素材。&quot; --online      research.py · 20-28   换行  复制     def parse(request, keyword=None, days=None):\n    match = re.search(r&quot;(\\d+)\\s*天&quot;, request)\n    span = days if days is not None else (int(match[1]) if match else 1 if &quot;今天&quot; in request else 7)\n    words = re.findall(r&quot;[a-zA-Z][a-zA-Z0-9.+-]*&quot;, request)\n    query = keyword or &quot; &quot;.join(words) or (&quot;AI Agent&quot; if &quot;智能体&quot; in request else\n        re.split(r&quot;领域|的热点|[，。]&quot;, re.sub(r&quot;调研|最近|一周|过去|\\d+天|今天&quot;, &quot;&quot;, request))[0].strip())\n    if not query or not 1 &lt;= span &lt;= 30:\n        raise ValueError(&quot;请用 --keyword 指定关键词，--days 限 1 到 30 天&quot;)\n    return query, span    先看 research.json 里的 query、days 和 captured。解析器识别英文关键词和常见时间表达。遇到中英文混排或难以拆分的选题，可以用下面两个参数覆盖自动结果。时间窗按运行时刻往回推，一天按 86400 秒计算。    终端   换行  复制     python studio.py start --online --keyword &quot;AI Agent&quot; --days 7    为什么评论最多的帖子也可能排在后面  先把发布时刻落在窗口之外的条目移走。对 URL 去掉片段和常见追踪参数，再按相同地址保留分数较高的一条。最后只留前十二条。这个步骤能合并同一链接的转发，无法判断两个网站是否转载了同一篇报道。    research.py · 78-102   换行  复制     def rank(rows, query, now, days):\n    pool = {}\n    terms = set(query.lower().split())\n    for r in rows:\n        age = (now - r[&quot;time&quot;]) / 86400\n        if not 0 &lt;= age &lt;= days or not r[&quot;title&quot;]:\n            continue\n        try:\n            url = canonical(r[&quot;url&quot;])\n        except ValueError:\n            continue\n        title = &quot; &quot;.join(r[&quot;title&quot;].split())[:180]\n        hits = sum(bool(re.search(r&quot;(?&lt;![a-z0-9])&quot;+re.escape(t)+r&quot;s?(?![a-z0-9])&quot;,title.lower()))\n                   if t.isascii() else t in title for t in terms)\n        if not hits or (&quot;ai&quot; in terms and len(terms) &gt; 1 and not any(t in title.lower() for t in terms - {&quot;ai&quot;})):\n            continue\n        fit = 45 * hits / len(terms)\n        fresh = 25 * (1 - age / days)\n        buzz = min(30, 5 * math.log1p(r[&quot;points&quot;] + 2 * r[&quot;comments&quot;]))\n        item = dict(r, title=title, url=url, score=round(fit + fresh + buzz, 2),\n                    parts=[round(x, 2) for x in (fit, fresh, buzz)],\n                    date=datetime.fromtimestamp(r[&quot;time&quot;], timezone.utc).isoformat())\n        if url not in pool or pool[url][&quot;score&quot;] &lt; item[&quot;score&quot;]:\n            pool[url] = item\n    return sorted(pool.values(), key=lambda r: (-r[&quot;score&quot;], r[&quot;url&quot;]))[:12]       信号  上限  设计理由    关键词命中比例  45 分  把主题相关性放在首位    距离窗口起点的相对新鲜度  25 分  越接近检索时刻，分数越高    积分与评论的对数  30 分  评论权重为积分的两倍，避免极端热度压过主题     回到随包演练。首条模拟数据有 80 积分和 24 条评论，讨论分约为 24.30。两个关键词全中，时效分满分，总分约为 94.30。RSS 没有同一套互动指标，讨论分按零处理，这会让排序偏向社区来源。做行业周报时，可以给官方来源单独保留名额。  核对讨论链接，分清线索与证据  线上模式按得分选第一条，把第二条列为对照。对于入选的 HN 讨论，程序会尝试查询原始条目，检查索引指向同一链接。接口不可用会显示待核对，链接不一致会中止。两条标题也可能讨论完全不同的事件。    research.py · 156-   换行  复制     def crosscheck(rows, problems):\n    &quot;&quot;&quot;复查讨论条目指向，不向候选 URL 自动发请求。&quot;&quot;&quot;\n    for r in rows:\n        r[&quot;checked&quot;] = &quot;仅订阅源元数据，需人工核读原文&quot;\n        if r[&quot;source&quot;] != &quot;HN&quot;:\n            continue\n        item = r[&quot;thread&quot;].split(&quot;=&quot;)[-1]\n        if not item.isdecimal():\n            raise ValueError(&quot;无效讨论 ID&quot;)\n        try:\n            record = json.loads(fetch(f&quot;https://hacker-news.firebaseio.com/v0/item/{item}.json&quot;))\n        except (requests.RequestException, ValueError):\n            r[&quot;checked&quot;] = &quot;讨论接口不可用，需人工核对&quot;\n            problems.append(r[&quot;checked&quot;]+&quot; &quot;+r[&quot;thread&quot;])\n            continue\n        if not record or record.get(&quot;deleted&quot;) or record.get(&quot;dead&quot;):\n            raise ValueError(&quot;候选讨论已经失效，需重新选题&quot;)\n        if canonical(record.get(&quot;url&quot;) or r[&quot;thread&quot;]) != r[&quot;url&quot;]:\n            raise ValueError(&quot;讨论与索引指向不同的原文，请核对来源&quot;)\n        r[&quot;checked&quot;] = &quot;索引与讨论原文链接一致，内容仍需核读&quot;    这一步得到标题、日期、链接和讨论信号。接下来应打开原文核实具体结论。要拿已经查证的采访材料写深度稿，可复制 newsroom.json，把原句和出处替换为实查记录，再用下一章的 --brief 继续。候选不足两条时会报错，不混入示例。    终端   换行  复制     python -m unittest -v test_desk.Checks.test_rank test_desk.Checks.test_no_fallback test_desk.Checks.test_source_mismatch    Hacker News API · 条目字段 ↗   验收标准 能解释第一名的分数，指出两条记录各自的出处，并从 warnings 和 checked 判断还缺哪一步核实。    排查与思考 为什么同一个关键词明天可能排出不同结果？  窗口在移动，讨论积分也会变化。复盘时保留当次 research.json，比较 captured、日期、原始互动量和拆分分数。重新搜索并不能重放旧榜单。  "}, {"no": "03", "title": "LangChain Agent Loop 如何读取证据？从 @tool 到 Planner 的四节大纲", "desc": "追踪 read_materials 的请求与回执，把编辑要求变成受字段约束的 JSON 策划案。", "url": "03-skill.html", "words": "Planner 与 Agent Loop  把原始记录整理成一份可引用的 Brief  先跑第二个案例，再看 evidence 的两个分支。换书会的 A 来自清点表，剩余量由 Python 算出。产品试用和编辑部使用 claim 保存核对过的句子。B 是现场记录。angle 可以是问题，不能拿问题本身当证据。    终端   换行  复制     python studio.py start --brief brief.json\npython -c &quot;from desk import *; print(evidence(load_brief()))&quot;      desk.py · 14-34   换行  复制     def evidence(b):\n    keys = (&quot;topic&quot;, &quot;audience&quot;, &quot;scene&quot;, &quot;angle&quot;, &quot;cta&quot;, &quot;note&quot;,\n            &quot;source_a&quot;, &quot;source_b&quot;, &quot;label&quot;)\n    if not isinstance(b, dict):\n        raise ValueError(&quot;简报必须是 JSON 对象&quot;)\n    if &quot;claim&quot; not in b:\n        keys += (&quot;item&quot;, &quot;unit&quot;, &quot;destination&quot;)\n    if any(not isinstance(b.get(k), str) or not b[k].strip() for k in keys):\n        raise ValueError(&quot;缺少必填素材字段&quot;)\n    if &quot;claim&quot; in b:\n        if not isinstance(b[&quot;claim&quot;], str) or not b[&quot;claim&quot;].strip():\n            raise ValueError(&quot;缺少可核对的主张&quot;)\n        return {&quot;A&quot;: b[&quot;claim&quot;], &quot;B&quot;: b[&quot;note&quot;]}\n    n, m = b.get(&quot;arrived&quot;), b.get(&quot;taken&quot;)\n    if type(n) is not int or type(m) is not int or not 0 &lt;= m &lt;= n:\n        raise ValueError(&quot;清点表数量不成立&quot;)\n    return {\n        &quot;A&quot;: f&quot;{b[&#x27;item&#x27;]}共收到 {n} {b[&#x27;unit&#x27;]}，带走 {m} {b[&#x27;unit&#x27;]}，&quot;\n             f&quot;剩下 {n-m} {b[&#x27;unit&#x27;]}转入{b[&#x27;destination&#x27;]}。&quot;,\n        &quot;B&quot;: b[&quot;note&quot;],\n    }    新建自己的选题时，复制随包的 newsroom.json。把 source_a 与 source_b 写成可回查的凭证，保留单位、时间范围和限定语。涉及内部材料先确认可使用范围。    newsroom.json   换行  复制     {\n  &quot;topic&quot;: &quot;AI 写完了，谁来按发布键？&quot;,\n  &quot;tag&quot;: &quot;AI Agent&quot;,\n  &quot;audience&quot;: &quot;第一次把 AI 接进工作流的内容编辑&quot;,\n  &quot;scene&quot;: &quot;编辑已经关掉电脑，第二天才发现标题里的单位写错了。&quot;,\n  &quot;angle&quot;: &quot;把发布按钮放在工作流的哪一步，才能让人有机会改掉这个错？&quot;,\n  &quot;claim&quot;: &quot;试编的 36 份草稿中，有 9 份在复核时修改了标题。&quot;,\n  &quot;note&quot;: &quot;值班编辑把“借阅人数”改回了“借阅册数”，原始记录里没有借阅人数。&quot;,\n  &quot;source_a&quot;: &quot;虚构编辑部 · 试编清单&quot;,\n  &quot;source_b&quot;: &quot;虚构编辑部 · 值班手记&quot;,\n  &quot;label&quot;: &quot;虚构编辑实验&quot;,\n  &quot;cta&quot;: &quot;把你最不放心的一句话圈出来。谁能找到原始记录，谁又有权点下发布？&quot;\n}    一次工具调用为什么需要两次模型响应  第一次 AIMessage 请求读取材料，LangChain 执行工具，把返回值写成 ToolMessage。第二次模型响应才包含交付内容。工具没有路径参数，调用者只能看到这个角色收到的数据。演练模型走同一条消息路径，最后返回本地 example。    agents.py · 27-50   换行  复制     def source_tool(payload):\n    @tool\n    def read_materials() -&gt; str:\n        &quot;&quot;&quot;读取本角色获准查看的材料和交付样例。&quot;&quot;&quot;\n        return json.dumps(payload, ensure_ascii=False)\n    return read_materials\n\n\nclass Rehearsal(BaseChatModel):\n    @property\n    def _llm_type(self):\n        return &quot;editorial-rehearsal&quot;\n\n    def bind_tools(self, tools, **kwargs):\n        return self\n\n    def _generate(self, messages, stop=None, run_manager=None, **kwargs):\n        if isinstance(messages[-1], ToolMessage):\n            example = json.loads(messages[-1].content)[&quot;example&quot;]\n            answer = AIMessage(content=json.dumps(example, ensure_ascii=False))\n        else:\n            answer = AIMessage(content=&quot;&quot;, tool_calls=[\n                {&quot;name&quot;: &quot;read_materials&quot;, &quot;args&quot;: {}, &quot;id&quot;: uuid4().hex}])\n        return ChatResult(generations=[ChatGeneration(message=answer)])    把完整工作流缩小到一个工具实验，直接打印消息类型。正常情况下依次看到 human、ai、tool、ai。第一条 ai 即使没有文字，也可能包含有效的工具调用。    终端   换行  复制     python -c &quot;from agents import *; a=create_agent(model=Rehearsal(),tools=[source_tool({&#x27;example&#x27;:{&#x27;hook&#x27;:&#x27;先查原始记录&#x27;}})]); r=a.invoke({&#x27;messages&#x27;:[{&#x27;role&#x27;:&#x27;user&#x27;,&#x27;content&#x27;:&#x27;请读取材料&#x27;}]}); print([m.type for m in r[&#x27;messages&#x27;]])&quot;    让 Planner 交出可执行的大纲  策划案由 audience、hook、outline 和 boundary 组成。真实模型可以换角度和小标题，字段和四个段落的数量保持一致。assign 先检查工具回执，再解析 JSON，最后通过 contract 检查嵌套结构。即便返回值恰好符合格式，漏读素材也要拒绝。    agents.py · 76-   换行  复制     def assign(role, data, example, live=False):\n    material = source_tool({&quot;data&quot;: data, &quot;example&quot;: example})\n    agent = create_agent(model=chat_model(live), tools=[material], system_prompt=RULES + ROLES[role])\n    result = agent.invoke({&quot;messages&quot;: [{&quot;role&quot;: &quot;user&quot;, &quot;content&quot;: &quot;读取材料并交稿。&quot;}]},\n                          config={&quot;recursion_limit&quot;: 8})\n    messages = result[&quot;messages&quot;]\n    receipts = [m for m in messages if isinstance(m, ToolMessage)]\n    if len(receipts) != 1 or receipts[0].name != &quot;read_materials&quot; or receipts[0].status != &quot;success&quot;:\n        raise ValueError(&quot;需要一次成功的工具回执&quot;)\n    value = json.loads(messages[-1].content)\n    contract(value, example)\n    return value      终端   换行  复制     python -m unittest -v test_studio.StudioTests.test_no_receipt    LangChain 文档 · 模型与工具循环 ↗   验收标准 能从 plan.json 找到读者、切入问题、大纲和事实边界。把带走数量改为 60 后，能从 evidence 算出剩下 26 本。    排查与思考 为什么只允许一次工具回执？  这个工具一次返回完整材料。若要让模型自行多轮查找资料，需要把回执规则改为核对必读来源，并给搜索轮数、费用和执行时间设上限。  "}, {"no": "04", "title": "LangGraph StateGraph 如何并行分稿？等作者、导演和设计师全部交稿再汇合", "desc": "用三组互不覆盖的状态字段和一条汇合边，验证 Publisher 只在材料齐全时启动。", "url": "04-delegate.html", "words": "StateGraph 并行分稿  每个节点只写自己负责的状态  writer 返回 writing，video 返回 direction，designer 返回 design。三位都读取同一份策划，没人需要先等另一位写完。设计师交的是配色和插图指令。真正画封面要等最终标题确定之后。    workflow.py · 49-69   换行  复制     def context(state):\n    r = state[&quot;report&quot;]\n    return {&quot;brief&quot;: r[&quot;brief&quot;], &quot;facts&quot;: r[&quot;facts&quot;], &quot;plan&quot;: state[&quot;plan&quot;],\n            &quot;request&quot;:r[&quot;request&quot;], &quot;analysis&quot;:r[&quot;analysis&quot;], &quot;sources&quot;:r[&quot;candidates&quot;][:2]}\n\n\ndef writer(state):\n    c = context(state)\n    return {&quot;writing&quot;: assign(&quot;writer&quot;, c, writing(c[&quot;brief&quot;], c[&quot;plan&quot;]), state[&quot;live&quot;])}\n\n\ndef video(state):\n    c = context(state)\n    return {&quot;direction&quot;: assign(&quot;video&quot;, c, {&quot;shots&quot;:shots(c[&quot;brief&quot;],c[&quot;plan&quot;])}, state[&quot;live&quot;])}\n\n\ndef designer(state):\n    c = context(state)\n    palette = {&quot;产品观察&quot;:&quot;ink&quot;, &quot;社区换书&quot;:&quot;clay&quot;}.get(c[&quot;brief&quot;].get(&quot;tag&quot;), &quot;pine&quot;)\n    example = {&quot;palette&quot;: palette, &quot;prompt&quot;: &quot;复古印刷风静物，纸张与编辑铅笔，墨绿和橙色，主题为&quot;+c[&quot;brief&quot;][&quot;topic&quot;]}\n    return {&quot;design&quot;: assign(&quot;designer&quot;, c, example, state[&quot;live&quot;])}    如果每个节点都把整个 state 复制一遍再返回，连只读的 brief 也可能在同一步被多次写回。LangGraph 默认单值字段可能因此报 InvalidUpdateError。最简单的解决方式是让各分支只返回自己的增量。  让三个起点共用一条汇合边  从 planner 出发的三条边负责分工。把三个名称放到同一个列表里传给 add_edge，才明确表达了要等齐三份稿件。试试三种不同顺序，观察 publisher 还在等谁。    workflow.py · 116-123   换行  复制         graph.add_edge(START, &quot;research&quot;)\n    graph.add_edge(&quot;research&quot;, &quot;planner&quot;)\n    branches = [&quot;writer&quot;, &quot;video&quot;, &quot;designer&quot;]\n    for branch in branches:\n        graph.add_edge(&quot;planner&quot;, branch)\n    graph.add_edge(branches, &quot;publisher&quot;)\n    graph.add_edge(&quot;publisher&quot;, &quot;reviewer&quot;)\n    graph.add_edge(&quot;reviewer&quot;, &quot;preview&quot;)     模拟交稿 · 点击三个角色，试试不同顺序 \n              图文作者交稿  导演交稿  设计师交稿  \n               重试另一种顺序   当三份结果都返回，publisher 可以按同一份标题和正文写渠道稿。若要做逐句改编的解说视频，导演必须先拿到文章，就应改成 writer 指向 video，再把汇合条件改为等待 video 和 designer。  用检查点证明三个角色在同一步  终端打印顺序只能说明谁先返回。测试还读取 get_state_history，确认某一步的 next 同时列出了三位创作者，再检查汇合后执行了哪些节点。    test_studio.py · 51-69   换行  复制         def test_join(self):\n        with SqliteSaver.from_conn_string(&quot;:memory:&quot;) as saver:\n            graph = build(saver)\n            config = {&quot;configurable&quot;: {&quot;thread_id&quot;: &quot;join&quot;}}\n            data = {&quot;job&quot;:{&quot;request&quot;:DEFAULT}, &quot;art&quot;:False, &quot;live&quot;: False, &quot;root&quot;: str(self.root)}\n            events = list(graph.stream(data, config, stream_mode=&quot;updates&quot;))\n            nodes = [key for event in events for key in event]\n            self.assertCountEqual(nodes[2:5], [&quot;writer&quot;, &quot;video&quot;, &quot;designer&quot;])\n            self.assertEqual(nodes[5:], [&quot;publisher&quot;, &quot;reviewer&quot;, &quot;preview&quot;, &quot;__interrupt__&quot;])\n            history = list(graph.get_state_history(config))\n            self.assertTrue(any(set(s.next) == {&quot;writer&quot;, &quot;video&quot;, &quot;designer&quot;} for s in history))\n            self.assertTrue(history[0].interrupts)\n            self.assertFalse(list(self.root.rglob(&quot;*.zip&quot;)))\n            folder = self.root/&quot;v1&quot;\n            for key,size in SIZES.items():\n                with Image.open(folder/&quot;covers&quot;/(key+&quot;.png&quot;)) as img:\n                    self.assertEqual(img.size,size)\n            self.assertEqual(len(list((folder/&quot;publish&quot;).glob(&quot;*.md&quot;))),4)\n            self.assertTrue((folder/&quot;subtitles.srt&quot;).is_file())      终端   换行  复制     python -m unittest -v test_studio.StudioTests.test_join    LangGraph 文档 · 节点与边 ↗   验收标准 先点击任意两个角色，渠道编辑仍在等待。最后一份到达才开始编写发布素材。实际测试也要确认审稿前没有归档 ZIP。    排查与思考 并行一定会快三倍吗？  三个请求可能争用同一模型服务，服务端还可能限流。记录三路各自耗时和整体耗时，观察最长的分支，再决定是否继续拆分。  "}, {"no": "05", "title": "Writer Agent 怎样写出有证据的长文？从四节大纲到公众号和短帖", "desc": "把标题、正文与短帖分开建模，用事实原句锁定来源，再给每一节分配不同的叙事任务。", "url": "05-checks.html", "words": "Writer 图文创作  给四节文章分别安排任务  打开第一期的 plan.json 和 article.md 对读。开头让读者看见一个现场，第二节提出能被检验的事实，第三节解释有哪些其他可能，最后留一个读者能做的动作。把四段职责放进数据结构，后面就可以单独改写开头。    desk.py · 37-46   换行  复制     def plan(b):\n    return {&quot;audience&quot;: b[&quot;audience&quot;], &quot;hook&quot;: b[&quot;angle&quot;],\n            &quot;outline&quot;: [&quot;先看现场&quot;, &quot;原始记录能证明什么&quot;, &quot;换个角度读这份记录&quot;, &quot;动手核对&quot;],\n            &quot;boundary&quot;: &quot;区分材料里的事实、作者的推断和需要读者亲自验证的部分。&quot;}\n\n\ndef writing(b, p):\n    a, note = evidence(b).values()\n    if b.get(&quot;tag&quot;) == &quot;AI Agent&quot; and &quot;虚构&quot; in b[&quot;label&quot;]:\n        context = (&quot;标题里的一个量词很容易被忽略。它可能在编辑台上只占一格，&quot;    在编辑部案例中，作者必须解释“改过标题”与“发现事实错误”之间的差别。一个可行的反例是标题只调整了语气。用这个反例去挑战结论，比让稿件泛泛地强调“注意真实性”更有用。  原句保留，解释留给作者  写作节点拿到材料 A 和 B。长文可以在两句之间铺垫、分析和举例。短帖换成提问开头，但保留两处原句。zip 的 strict 参数让大纲和段落一一对应，段落数不一致时立刻停止。    desk.py · 72-77   换行  复制         source = &quot;A&quot; if &quot;公开标题&quot; in b[&quot;label&quot;] else &quot;B&quot;\n    sections = [b[&quot;scene&quot;] + f&quot; [{source}]\\n\\n&quot; + p[&quot;hook&quot;] + &quot;\\n\\n&quot; + context,\n                a + &quot; [A]\\n\\n&quot; + limit, note + &quot; [B]\\n\\n&quot; + action, b[&quot;cta&quot;]]\n    return {&quot;title&quot;: b[&quot;topic&quot;], &quot;article&quot;: &quot;\\n\\n&quot;.join(\n        f&quot;## {h}\\n\\n{v}&quot; for h, v in zip(p[&quot;outline&quot;], sections, strict=True)),\n        &quot;post&quot;: f&#x27;{p[&quot;hook&quot;]}\\n\\n{a} [A]\\n\\n{note} [B]\\n\\n{b[&quot;cta&quot;]}&#x27;}    这里展示的是离线写法。开启真实模型后，模型可重写完整文章，程序会再次检查 A 和 B。把原句和来源标记放在一起，编辑能直接沿标记回到原始记录。  只换一个切入角度做对照  复制 newsroom.json，修改 angle 为“只改了标题，为什么封面也要重做？”，另存为 cover-case.json。对比两个版本的开头和短帖。模板模式下主体分析仍然相同，这可以帮助你定位哪些输出真正依赖这项输入。    终端   换行  复制     python studio.py start --brief newsroom.json\npython studio.py start --brief cover-case.json    要把同一流程迁到产品试用，换成 launch.json。试用记录只能支持“完成任务”，不能直接支持“满意”或“喜欢”。专业编辑往往就是在这一个动词上决定是否退稿。  下载对照案例 · 剪辑工具试用 ↗   验收标准 能在长文和短帖中分别找到 A、B，能指出作者分析从哪里开始，还能删掉一句原始材料不支持的判断。    排查与思考 如果希望长文引用更多资料怎么办？  先把固定的 A、B 换成带编号的证据列表。为每节大纲记录允许引用的编号，再更新工具、稿件校验和文末来源。只改提示词会让新增编号被现有校验器拒绝。  "}, {"no": "06", "title": "Video Agent 怎样把选题拍成短视频？用六段分镜生成口播稿和 SRT 字幕", "desc": "拆解景别、画面、台词和秒数，沿同一条时间轴输出拍摄脚本与字幕初稿。", "url": "06-artifacts.html", "words": "Video 分镜与字幕  先把每一镜写成四个字段  camera 交代景别与运动，visual 写画面，voice 给出实际要读的句子，seconds 分配时长。开场提出问题，接着还原现场，把两个来源分别给足阅读时间，最后用一组对照画面和一个提问收尾。    desk.py · 80-90   换行  复制     def shots(b, p):\n    a, note = evidence(b).values()\n    lines = [\n        (&quot;近景推入&quot;, &quot;先亮出选题，停在问号上&quot;, p[&quot;hook&quot;]),\n        (&quot;中景横移&quot;, &quot;展示工作台与记录，隐藏个人信息&quot;, b[&quot;scene&quot;] + (&quot; [A]&quot; if &quot;公开标题&quot; in b[&quot;label&quot;] else &quot; [B]&quot;)),\n        (&quot;俯拍定格&quot;, &quot;放大材料 A，逐行标出关键词&quot;, a + &quot; [A]&quot;),\n        (&quot;特写切换&quot;, &quot;翻到材料 B，给原句留出阅读时间&quot;, note + &quot; [B]&quot;),\n        (&quot;左右分屏&quot;, &quot;左侧保留原话，右侧列出待核对的问题&quot;, &quot;先看原文说了什么，再想想，我们有没有替它多说了一句？&quot;),\n        (&quot;镜头拉远&quot;, &quot;收在提问卡，给观众留出思考时间&quot;, b[&quot;cta&quot;])]\n    return [{&quot;camera&quot;: c, &quot;visual&quot;: v, &quot;voice&quot;: line, &quot;seconds&quot;: max(6, math.ceil(len(line)/4))}\n            for c, v, line in lines]    离线版按每秒约四个字符估时，每镜至少六秒。长英文标题、数字和停顿都会让这个假设失准。成稿前请实际读一遍，用录音中的时间替换估算值。  从同一个累积时钟导出三份稿  script.md 留下画面、口播和来源，voice.txt 去掉来源标记供朗读，subtitles.srt 只保留字幕和时间码。这里按字符分段，每段最多十六个字符，在所属镜头内均分时长。相邻字幕共用同一个边界，避免独立四舍五入留下缝隙。    delivery.py · 10-28   换行  复制     def clock(sec):\n    return f&quot;{sec//3600:02}:{sec//60%60:02}:{sec%60:02}&quot;\n\n\ndef script(shots):\n    elapsed, blocks, subtitles = 0, [], []\n    for i, s in enumerate(shots, 1):\n        start = elapsed\n        elapsed += s[&quot;seconds&quot;]\n        voice = re.sub(r&quot; \\[[AB]\\]&quot;, &quot;&quot;, s[&quot;voice&quot;])\n        blocks.append(f&#x27;## {clock(start)} – {clock(elapsed)} · {s[&quot;camera&quot;]}\\n\\n&#x27;\n                      f&#x27;画面　{s[&quot;visual&quot;]}\\n\\n口播　{s[&quot;voice&quot;]}&#x27;)\n        parts = [voice[k:k+16] for k in range(0,len(voice),16)]\n        def mark(n):\n            ms = round(1000*(start+s[&quot;seconds&quot;]*n/len(parts)))\n            return f&quot;{clock(ms//1000)},{ms%1000:03}&quot;\n        for n,text in enumerate(parts):\n            subtitles.append(f&quot;{len(subtitles)+1}\\n{mark(n)} --&gt; {mark(n+1)}\\n{text}&quot;)\n    return &quot;\\n\\n&quot;.join(blocks), &quot;\\n\\n&quot;.join(subtitles)+&quot;\\n&quot;, elapsed    用第一期样稿复盘。第二个镜头的开始时刻必须等于第一镜的结束时刻。若给第一镜再留两秒，后面每一镜都要顺延，最后一条字幕也不能提前结束。  动手改一次时长  在项目目录运行这个小实验。只修改内存里的第一镜，不会改变磁盘上的原件。再用单元测试检查时间连续性和引用标记。    终端   换行  复制     python -c &quot;from desk import *; from delivery import script; b=load_brief(&#x27;newsroom.json&#x27;); s=shots(b,plan(b)); print(script(s)[2]); s[0][&#x27;seconds&#x27;]+=2; print(script(s)[2])&quot;\npython -m unittest -v test_desk.Checks.test_time    把字幕文件导入剪辑工具后，优先修正断句，再按实录调整进出点。本项目交付的是拍摄与剪辑材料，尚需自行录制和剪辑视频。   验收标准 增加两秒后总时长也增加两秒，口播稿没有朗读来源编号，审稿脚本仍能找到证据。    排查与思考 为什么字幕里一句话可能断在词中间？  按字符等分只解决时长和覆盖问题。可以先按标点拆短句，再按各句实际字数分配镜内时长。拿到录音后，优先以真实语音边界为准。  "}, {"no": "07", "title": "Designer Agent 怎么做中文封面？让图像模型画插图，用 Pillow 排三种尺寸", "desc": "把插图、标题和版式拆开，一次生成横版、图文竖版与短视频封面，改标题时重新排版。", "url": "07-quality.html", "words": "Designer 封面设计  先把设计方案和最终像素分开  设计师先交 palette 和 prompt。默认模式根据配色绘制纸张与节点图形。明确开启 --art 时，程序向配置的图像服务请求一张无字插图。两种模式都在本地用稿件的 title 排中文，标题不会从画面中反向识别。    workflow.py · 65-69   换行  复制     def designer(state):\n    c = context(state)\n    palette = {&quot;产品观察&quot;:&quot;ink&quot;, &quot;社区换书&quot;:&quot;clay&quot;}.get(c[&quot;brief&quot;].get(&quot;tag&quot;), &quot;pine&quot;)\n    example = {&quot;palette&quot;: palette, &quot;prompt&quot;: &quot;复古印刷风静物，纸张与编辑铅笔，墨绿和橙色，主题为&quot;+c[&quot;brief&quot;][&quot;topic&quot;]}\n    return {&quot;design&quot;: assign(&quot;designer&quot;, c, example, state[&quot;live&quot;])}       输出  尺寸  项目里的用途    covers/wide.png  1600 × 900  公众号和 B站的横版素材    covers/note.png  1080 × 1440  小红书图文素材    covers/story.png  1080 × 1920  抖音竖屏素材     这些是本项目的工作尺寸。正式投放前还要在目标平台预览裁切范围。首期封面点击即可查看原始大小。  打开本地渲染的横版封面 ↗  先算剩余空间，再决定字号  横版左侧放标题、右侧放图。竖版把插图下移，标题占据上方空间。用 getlength 测量文字真实宽度，逐步缩小字号。遇到逗号时尝试按语义分行，避免把问号单独挤到新行。    covers.py · 74-   换行  复制         s = int(unit*.76 if wide else min(.76*w,.43*h))\n    x = w-margin-s if wide else (w-s)//2\n    y = (h-s)//2 if wide else h-2*margin-s-int(unit*.035)\n    if art is None:\n        illustration(d,x,y,s,bg,accent,warm)\n    else:\n        im.paste(ImageOps.fit(art,(s,s)),(x,y))\n    width = (x if wide else w)-2*margin\n    top, bottom = margin*2, h-2*margin if wide else y-margin//2\n    for n in range(int(unit*.145), 15, -2):\n        f = font(n)\n        lines = [&quot;&quot;]\n        for char in title:\n            if f.getlength(lines[-1]+char)&gt;width:\n                lines.append(&quot;&quot;)\n            lines[-1] += char\n        if &quot;，&quot; in title:\n            first, rest = title.split(&quot;，&quot;, 1)\n            if rest and max(f.getlength(first+&quot;，&quot;), f.getlength(rest)) &lt;= width:\n                lines = [first+&quot;，&quot;,rest]\n        if len(lines)&gt;1 and len(lines[-1]) &lt; 3 and n &gt; 32:\n            continue\n        if len(lines)*n*1.19 &lt;= bottom-top and all(t[0] not in &quot;？！，。、&quot; for t in lines):\n            break\n    start = top + (bottom-top-len(lines)*n*1.19)/2\n    for i,t in enumerate(lines):\n        d.text((margin,start+i*n*1.19), t, font=f, anchor=&quot;lt&quot;, stroke_width=max(1,n//45),\n               fill=PAPER if i==0 else accent)\n    buf=BytesIO()\n    im.save(buf, format=&quot;PNG&quot;)\n    return buf.getvalue()    打开三张图片，观察标题的断行位置。在 Linux 上若找不到字体，把 STUDIO_FONT 设成可读取的中文字体路径。即使输出尺寸正确，缺字的图片依然要退回。  只在需要时调用生成式配图  下面的函数要求图像接口返回 base64 数据。项目只取一张图，分别放进三种画布。模型名称、服务地址与密钥的设置放在第十二章。先用测试替身检验接口返回的数据能否被识别。    covers.py · 24-37   换行  复制     def generate_art(prompt):\n    from openai import OpenAI\n    client = OpenAI(api_key=os.environ[&quot;STUDIO_IMAGE_KEY&quot;], base_url=os.environ[&quot;STUDIO_IMAGE_URL&quot;],\n                    timeout=180, max_retries=0)\n    result = client.images.generate(model=os.environ[&quot;STUDIO_IMAGE_MODEL&quot;],\n                                    prompt=prompt + &quot;。方形构图，原创静物插画，不含人物、文字或商标。&quot;,\n                                    size=&quot;1024x1024&quot;, n=1)\n    if not result.data[0].b64_json:\n        raise ValueError(&quot;图像服务须返回 b64_json&quot;)\n    data = base64.b64decode(result.data[0].b64_json, validate=True)\n    with Image.open(BytesIO(data)) as im:\n        if im.width * im.height &gt; 16_000_000:\n            raise ValueError(&quot;底图尺寸过大&quot;)\n        return im.convert(&quot;RGB&quot;)      终端   换行  复制     python -m unittest -v test_studio.StudioTests.test_image_adapter test_studio.StudioTests.test_join    配图阶段位于 preview。若开启 --art，退修再生成预览时也会再次调用服务，可能计费。批准时直接读取已审图片，不会再画一遍。   验收标准 检查标题与 draft.json 一致，标点、字号和安全边距合理。确认三张图片的实际像素，并能说清楚图像模型负责哪一层。    排查与思考 为什么不用一条指令直接让模型生成三张带字海报？  三张图可能出现不同的字形、文案或构图。固定标题数据和本地版式，可以逐字核对版本，减少同一条标题在不同画幅里发生偏移的机会。  "}, {"no": "08", "title": "Publisher Agent 如何做一稿多发？把同一选题写成公众号、小红书、抖音和 B站素材", "desc": "统一主标题与证据，分开生成平台备选标题、摘要、发布语、话题标签和封面索引。", "url": "08-model.html", "words": "Publisher 平台文案  先画清楚共用字段与渠道字段  主标题、来源、文章和分镜归整期稿件所有。每个平台另有 headline、summary、copy 和 tags。改主标题会更新四份文件的页首和三张封面。改渠道的备选标题只影响该平台。    workflow.py · 72-77   换行  复制     def publisher(state):\n    c = context(state)\n    d = state[&quot;writing&quot;] | state[&quot;direction&quot;] | {&quot;design&quot;: state[&quot;design&quot;]}\n    copy = channels(c[&quot;brief&quot;], d[&quot;title&quot;], d[&quot;post&quot;])\n    d[&quot;channels&quot;] = assign(&quot;publisher&quot;, c | {&quot;draft&quot;:d}, copy, state[&quot;live&quot;])\n    return {&quot;draft&quot;: d}    在演练案例中，公众号保留完整的长文，小红书拿到短帖，抖音先给出一个问题，B站说明这一期将拆解什么。真实模型看到三路创作结果，可以把视频中的具体画面写进简介。  把四份文案和配图一一对应  发布文件由 export 从同一版 draft 渲染。平台与图片的对应关系只有一处定义。换尺寸时先调整配图映射，再查文件是否存在。整理素材的 Publisher 没有社交账户，也没有发帖权限。    delivery.py · 6-7   换行  复制     PLATFORMS = {&quot;wechat&quot;: (&quot;公众号&quot;, &quot;wide&quot;), &quot;xiaohongshu&quot;: (&quot;小红书&quot;, &quot;note&quot;),\n             &quot;douyin&quot;: (&quot;抖音&quot;, &quot;story&quot;), &quot;bilibili&quot;: (&quot;B站&quot;, &quot;wide&quot;)}      delivery.py · 55-64   换行  复制         files[&quot;cover-prompt.txt&quot;] = draft[&quot;design&quot;][&quot;prompt&quot;]\n    for name, size in SIZES.items():\n        files[f&quot;covers/{name}.png&quot;] = cover(title, draft[&quot;design&quot;], size, art)\n    for key, (name, fmt) in PLATFORMS.items():\n        c = draft[&quot;channels&quot;][key]\n        body = draft[&quot;article&quot;] if key == &quot;wechat&quot; else c[&quot;copy&quot;]\n        if key == &quot;wechat&quot;:\n            body = c[&quot;copy&quot;]+&quot;\\n\\n&quot;+body\n        files[f&quot;publish/{key}.md&quot;] = (f&#x27;# {title}\\n\\n备选标题　{c[&quot;headline&quot;]}\\n\\n{name} · 封面 covers/{fmt}.png\\n\\n&#x27;\n            f&#x27;摘要　{c[&quot;summary&quot;]}\\n\\n{body}\\n\\n&#x27;+&quot; &quot;.join(c[&quot;tags&quot;])+refs)       打开文件  检查什么    publish/wechat.md  摘要有没有提前说清这期能解决的问题    publish/xiaohongshu.md  短帖是否可以独立阅读，话题是否相关    publish/douyin.md  开头和第一镜是否呼应，竖图是否正确    publish/bilibili.md  简介能否说明观众看完会学到什么     用一个错误检验渠道稿有没有漏审  把一条原文中没有的数字偷偷写进公众号摘要。只检查文章和分镜的工作流会放过它。这个项目会把 headline、summary、copy 和 tags 一并纳入数字检查。    终端   换行  复制     python -m unittest -v test_desk.Checks.test_platform    进入首页的交付预览，选择“发布”，依次切换四个平台。把其中一份的备选标题抄到封面之前，先确认它是否改变了原文的含义。若决定采用，改 draft.json 副本的 title 再走退修流程。   验收标准 四个文件都能定位到对应封面、原始材料和本平台文案。更改任意渠道的事实性数字都会进入审核范围。    排查与思考 修改了长文，短帖和渠道简介会自动重写吗？  退修会保留编辑提交的其他字段。正文中的观点变了，编辑还要同步调整 post、shots 和 channels。只有直接引用同一字段的部分，例如主标题，才会一起更新。  "}, {"no": "09", "title": "Reviewer Agent 如何验稿？让 Python 查错引和数字，让编辑判断语义", "desc": "用三种坏稿测试规则，再复现一个数字完全正确、结论却错误的案例。", "url": "09-review.html", "words": "Reviewer 事实核查  先处理可以确定判断的错误  校验器逐层检查标题、镜头、渠道字段和设计参数。随后在长文、短帖、整段口播中查找带编号的完整原句。最后再比较数字集合。实际剪辑时长属于制作信息，单独检查，不当作新闻数字。    desk.py · 108-   换行  复制     def validate(b, d):\n    if not isinstance(d, dict) or set(d) != {&quot;title&quot;, &quot;article&quot;, &quot;post&quot;, &quot;shots&quot;, &quot;design&quot;, &quot;channels&quot;}:\n        raise ValueError(&quot;交稿字段不完整&quot;)\n    if len(check_text(d[&quot;title&quot;])) &gt; 28 or &quot;\\n&quot; in d[&quot;title&quot;]:\n        raise ValueError(&quot;标题限单行 28 字&quot;)\n    if not isinstance(d[&quot;shots&quot;], list) or len(d[&quot;shots&quot;]) != 6:\n        raise ValueError(&quot;需要六个镜头&quot;)\n    texts = [d[&quot;title&quot;], check_text(d[&quot;article&quot;]), check_text(d[&quot;post&quot;])]\n    for s in d[&quot;shots&quot;]:\n        if set(s) != {&quot;camera&quot;, &quot;visual&quot;, &quot;voice&quot;, &quot;seconds&quot;} or type(s[&quot;seconds&quot;]) is not int or not 2 &lt;= s[&quot;seconds&quot;] &lt;= 90:\n            raise ValueError(&quot;检查镜头字段与时长&quot;)\n        texts.extend(check_text(s[k]) for k in (&quot;camera&quot;, &quot;visual&quot;, &quot;voice&quot;))\n    if set(d[&quot;channels&quot;]) != {&quot;wechat&quot;,&quot;xiaohongshu&quot;,&quot;douyin&quot;,&quot;bilibili&quot;}:\n        raise ValueError(&quot;平台清单不全&quot;)\n    for c in d[&quot;channels&quot;].values():\n        if set(c) != {&quot;headline&quot;, &quot;summary&quot;, &quot;copy&quot;, &quot;tags&quot;} or not isinstance(c[&quot;tags&quot;], list) or not c[&quot;tags&quot;]:\n            raise ValueError(&quot;缺少发布素材&quot;)\n        texts.extend(check_text(x) for x in [c[&quot;headline&quot;], c[&quot;summary&quot;], c[&quot;copy&quot;], *c[&quot;tags&quot;]])\n    if set(d[&quot;design&quot;]) != {&quot;palette&quot;, &quot;prompt&quot;} or d[&quot;design&quot;][&quot;palette&quot;] not in (&quot;pine&quot;, &quot;ink&quot;, &quot;clay&quot;):\n        raise ValueError(&quot;未知封面配色&quot;)\n    check_text(d[&quot;design&quot;][&quot;prompt&quot;])\n    facts = evidence(b)\n    for part in (d[&quot;article&quot;], d[&quot;post&quot;], &quot;\\n&quot;.join(s[&quot;voice&quot;] for s in d[&quot;shots&quot;])):\n        for key, fact in facts.items():\n            if fact + f&quot; [{key}]&quot; not in part:\n                raise ValueError(f&quot;缺少原句或错引 [{key}]&quot;)\n    allowed = set(re.findall(r&quot;\\d+&quot;, &quot; &quot;.join([*facts.values(), b[&quot;scene&quot;], b[&quot;topic&quot;], b.get(&quot;tag&quot;,&quot;&quot;)])))\n    for t in texts:\n        if set(re.findall(r&quot;\\d+&quot;, t)) - allowed:\n            raise ValueError(&quot;发现素材以外的数字&quot;)\n        if set(re.findall(r&quot;\\[([^\\]]+)\\]&quot;, t)) - {&quot;A&quot;, &quot;B&quot;} - set(re.findall(r&quot;\\[([^\\]]+)\\]&quot;, &quot; &quot;.join(facts.values()))):\n            raise ValueError(&quot;未知来源编号&quot;)      终端   换行  复制     python -m unittest -v test_desk.Checks.test_reference test_desk.Checks.test_shots test_desk.Checks.test_claim    先破坏一个来源，再删掉一镜，最后追加一个从未出现的数字。每次只改一个条件。测试通过，意味着程序按预期拒绝了坏稿。  亲手构造一个会通过检查的错误  运行下面这一行。它保留清点表原句，又在短帖里加了一句“现场有 61 人到场”。61 这个数字已经出现在清点表中，匹配不会报错。真正的问题是对象从书换成了人。    终端   换行  复制     python -c &quot;from test_desk import Checks; from desk import validate; c=Checks(); c.setUp(); c.d[&#x27;post&#x27;]+=&#x27;现场有 61 人到场。&#x27;; validate(c.b,c.d); print(&#x27;规则已通过，人数仍无依据&#x27;)&quot;    回到编辑部案例。9 份稿件改过标题，可以算出修改占比，却不能当成事实错误率。还得有人记录每一次修改的理由。把这个差别写进 review.md 的复核意见，比一句“整体表现良好”更能帮助编辑。  让 Reviewer 接收证据与各平台文案    workflow.py · 80-86   换行  复制     def reviewer(state):\n    c = context(state)\n    draft = state[&quot;draft&quot;]\n    validate(c[&quot;brief&quot;], draft)\n    example = {&quot;finding&quot;:&quot;字段、来源标记和新增数字检查通过。仍需核实主语与单位。&quot;,\n               &quot;advice&quot;:&quot;对照 A、B 阅读所有文案，核实因果关系、授权和封面文字，再试读口播。&quot;}\n    return {&quot;review&quot;: assign(&quot;reviewer&quot;, c | {&quot;draft&quot;: draft}, example, state[&quot;live&quot;])}    默认演练给出固定复核清单，真实模式让模型逐项提出疑点。两种模式都保留人工确认。审稿时从 research.md 的每个链接回查，尤其注意讨论转述、原始发布、统计范围和引用许可。线上工具核对了地址也不能证明结论成立。  下载反例练习 · 一本旧书的下一站 ↗   验收标准 能解释三个坏样本分别在哪里被拒绝，再指出一条即使运行成功也应被退回的内容，并给出需要补交的证据。    排查与思考 能不能让模型代替终审？  如果写作和复核模型都把完成理解为满意，它们可能犯同一个错误。终审要看原始材料和实际导出的图片，不能只看模型评语。  "}, {"no": "10", "title": "LangGraph Checkpoint 怎么跨进程恢复？用 SQLite 和 thread_id 找回昨天的待审稿", "desc": "把编辑可见的文件与可恢复的图状态分开，读懂 get_state、next 和 interrupt 的关系。", "url": "10-checkpoint.html", "words": "SQLite 检查点  任务 ID、版本号、确认码分别解决什么问题  任务 ID 选中一条工作流。版本号标明它经历了几轮编辑。确认码来自本次文件清单，用来核对所看见的内容。相同内容可能得到相同的码，它不能替代任务 ID。     位置  保存什么    runs/studio.sqlite  各个任务的检查点、状态和中断    runs/任务ID/v1/  第一版可见文件及清单    runs/任务ID/v2/  提交修改后生成的第二版       studio.py · 101-104   换行  复制         args = p.parse_args()\n    Path(&quot;runs&quot;).mkdir(exist_ok=True)\n    with SqliteSaver.from_conn_string(&quot;runs/studio.sqlite&quot;) as saver:\n        run(build(saver), args)    每次启动命令都会重新连接这个数据库。程序把同一个任务 ID 放回 configurable.thread_id，再调用 get_state。只拿走文章和封面，无法在另一台机器恢复图。  观察查询状态和执行工作流的区别    studio.py · 38-65   换行  复制     def run(graph, args):\n    new = args.action == &quot;start&quot;\n    tid = uuid4().hex if new else args.thread\n    if not re.fullmatch(&quot;[0-9a-f]{32}&quot;, tid):\n        raise ValueError(&quot;请提供完整的任务 ID&quot;)\n    config = {&quot;configurable&quot;: {&quot;thread_id&quot;: tid}}\n    print(&quot;任务 ID&quot;, tid)\n    if new:\n        path = args.brief\n        if args.request.endswith(&quot;.json&quot;) and not path and not args.online:\n            path = args.request\n        mode = &quot;online&quot; if args.online else &quot;brief&quot; if path else &quot;demo&quot;\n        job = dict(request=(&quot;使用指定简报&quot; if path and args.request in (DEFAULT,path) else args.request), mode=mode, keyword=args.keyword, days=args.days, path=path)\n        request = {&quot;job&quot;: job, &quot;live&quot;: args.live, &quot;art&quot;:args.art, &quot;root&quot;: f&quot;runs/{tid}&quot;}\n        print(&quot;来源&quot;, mode, &quot;文本模型&quot;, args.live, &quot;生成式配图&quot;, args.art)\n    else:\n        state = graph.get_state(config)\n        if not state.values:\n            raise ValueError(&quot;任务不存在，请检查 ID 与当前目录&quot;)\n        request = None if args.action == &quot;status&quot; else resume(state, args)\n\n    if request is not None:\n        for update in graph.stream(request, config, stream_mode=&quot;updates&quot;):\n            for node in update:\n                if node != &quot;__interrupt__&quot;:\n                    print(&quot;完成&quot;, node)\n    state = graph.get_state(config)\n    if state.interrupts:    start 构造新输入，status 只读检查点，approve 和 revise 都要先检查待审状态。stream 输出每个节点交回的更新。命令行只打印完成的节点名，原始材料保存在本机。  模拟一次隔夜接稿  先执行第一条命令，记录 ID。关闭终端后，回到同一个 studio 目录，激活虚拟环境，把下方的任务ID换成刚才的值。    终端   换行  复制     python studio.py start --brief launch.json      终端   换行  复制     source .venv/bin/activate\npython studio.py status 任务ID    对照两次输出。目录与确认码应当相同，第二次不会出现完成 writer，也没有多出一个 v2。任务数据库和各版本文件含有素材内容，移机前先停掉进程，完整复制 runs 目录并限制访问。  LangGraph 文档 · 持久化 ↗   验收标准 终端重启后仍能查到待审版本。能区分模型生成失败后的未完成状态、等待编辑和已经归档三种情况。    排查与思考 为什么换了文件夹就提示任务不存在？  数据库和版本目录使用相对路径。在原项目目录运行，或检查迁移时是否保留了整套 runs。每次在空目录启动都会连接一个新的库。  "}, {"no": "11", "title": "LangGraph interrupt 怎样接住人工退修？用 Command 和 SHA-256 锁定发布版本", "desc": "改一次标题，重绘三张封面，验证旧确认码和被替换的图片都无法通过审批。", "url": "11-approve.html", "words": "interrupt 与退修  在 interrupt 之前完成全部文件写入  preview 生成文案、字幕和图片，再把清单指纹保存到图中。下一节点 editorial 只负责暂停。LangGraph 恢复时会从中断所在节点的开头重新执行，所以创建目录、调用图像服务这些动作留在上一节点。    workflow.py · 89-108   换行  复制     def preview(state):\n    folder = Path(state[&quot;root&quot;]) / f&#x27;v{state[&quot;version&quot;]}&#x27;\n    art = generate_art(state[&quot;draft&quot;][&quot;design&quot;][&quot;prompt&quot;]) if state[&quot;art&quot;] else None\n    files = export(state[&quot;report&quot;], state[&quot;plan&quot;], state[&quot;draft&quot;], state[&quot;review&quot;], art)\n    fingerprint = save(folder, files)\n    return {&quot;folder&quot;: str(folder), &quot;fingerprint&quot;:fingerprint, &quot;code&quot;: fingerprint[:16]}\n\n\ndef editorial(state):\n    decision = interrupt({&quot;folder&quot;: state[&quot;folder&quot;], &quot;code&quot;: state[&quot;code&quot;]})\n    return {&quot;decision&quot;: decision}\n\n\ndef revise(state):\n    return {&quot;draft&quot;: state[&quot;decision&quot;][&quot;draft&quot;], &quot;version&quot;: state[&quot;version&quot;] + 1}\n\n\ndef archive(state):\n    path = approve(state[&quot;folder&quot;], state[&quot;fingerprint&quot;], state[&quot;decision&quot;][&quot;code&quot;])\n    return {&quot;archive&quot;: str(path)}    为什么要在 Command 之前检查文件  先验证当前确实存在等待中的审稿任务，再把磁盘清单与检查点中的完整摘要对照，逐一核查文件。修订副本也先经过结构和事实检查。这样输错确认码仍有机会重试。    studio.py · 17-35   换行  复制     def resume(state, args):\n    if state.next != (&quot;editorial&quot;,) or not state.interrupts:\n        raise ValueError(&quot;当前任务没有正在等待的审稿请求&quot;)\n    values = state.values\n    inspect(values[&quot;folder&quot;], values[&quot;fingerprint&quot;])\n    code = values[&quot;fingerprint&quot;][:16]\n    if code != values[&quot;code&quot;]:\n        raise ValueError(&quot;原稿已改变，需恢复原稿&quot;)\n    if args.action == &quot;approve&quot;:\n        if args.code != code:\n            raise ValueError(&quot;版本确认码有误，仍在等待审稿&quot;)\n        decision = {&quot;action&quot;: &quot;approve&quot;, &quot;code&quot;: code}\n    else:\n        draft = json.loads(args.file.read_bytes())\n        validate(values[&quot;report&quot;][&quot;brief&quot;], draft)\n        if draft == values[&quot;draft&quot;]:\n            raise ValueError(&quot;没有改动，请编辑副本后再提交&quot;)\n        decision = {&quot;action&quot;: &quot;revise&quot;, &quot;draft&quot;: draft}\n    return Command(resume=decision)    启动一期新的演练，复制待审目录中的 draft.json 为工作目录的 edited.json。若已有同名文件，改用新文件名。把 title 改成“稿件写好了，最后谁确认？”，其他字段保持不动。    终端   换行  复制     python studio.py start      终端   换行  复制     cp -n runs/任务ID/v1/draft.json edited.json      终端   换行  复制     python studio.py revise 任务ID edited.json\npython studio.py status 任务ID    退修走 reviewer、preview，再次停在 editorial。打开 v2 对照三张图片、文章和四个平台的主标题。若此前用了 --live 或 --art，审稿或配图会再次请求外部服务。  把确认范围扩到整套素材    review.py · 25-   换行  复制     def inspect(folder, fingerprint):\n    folder = Path(folder)\n    manifest = (folder/&quot;manifest.json&quot;).read_bytes()\n    if hashlib.sha256(manifest).hexdigest() != fingerprint:\n        raise ValueError(&quot;清单与检查点不符&quot;)\n    files = {name:(folder/name).read_bytes() for name in json.loads(manifest)}\n    if digest(files) != manifest:\n        raise ValueError(&quot;待审原件已改变，请恢复后再操作&quot;)\n    return files | {&quot;manifest.json&quot;:manifest}\n\n\ndef approve(folder, fingerprint, code):\n    if code != fingerprint[:16]:\n        raise ValueError(&quot;版本确认码有误&quot;)\n    files = inspect(folder, fingerprint)\n    target = Path(folder) / (&quot;reviewed-&quot; + code + &quot;.zip&quot;)\n    with ZipFile(target, &quot;x&quot;, ZIP_DEFLATED) as out:\n        for name, blob in files.items():\n            out.writestr(name, blob)\n        out.writestr(&quot;REVIEW.txt&quot;, &quot;编辑复核记录 &quot; + code + &quot;，仅本地归档，未发布。&quot;)\n    return target    先故意用旧确认码。命令应拒绝这次操作。读完 v2 并同意归档后，再执行第二条。指纹能验证内容有没有改变，不能验证操作人是谁。这个项目适合单人本地操作。    终端   换行  复制     python studio.py approve 任务ID 旧确认码      终端   换行  复制     python studio.py approve 任务ID 新确认码    打开 reviewed 压缩包。它只收录清单列出的文件、清单本身和 REVIEW.txt。工作目录里碰巧放着的录音、密钥或临时笔记不会一起打包。项目不会登录平台发帖。  LangGraph 文档 · 暂停与恢复 ↗   验收标准 旧码被拒绝后仍能继续，v1 保持不变。新版本核准后得到 ZIP，再次批准同一任务会被拒绝。    排查与思考 直接在待审文件夹修了错字怎么办？  先另存修改内容，再恢复原件。把改动写进 draft.json 副本，通过 revise 生成新版本。原件已经丢失时需要恢复备份，或开新任务重新送审。  "}, {"no": "12", "title": "接入真实大模型后怎样评测七个 Agent？分开验证检索、Tool Calling 和图像生成", "desc": "按成本逐步开启 --online、--live 和 --art，记录首轮交稿率、事实问题、人工返工与调用成本。", "url": "12-live.html", "words": "模型接入与评测  分三次打开外部能力     参数  请求发往哪里  用来回答什么    --online  公开搜索、订阅与讨论接口  最近有哪些候选线索    --live  自行指定的兼容聊天模型  能否按七个角色要求完成创作与复核    --art  自行指定的兼容图像服务  能否获得符合选题的插图     这三个开关相互独立。先用本地简报验证文本，再单独验证图像，最后组合运行。配置对应的环境变量后才执行相关命令。模型调用可能计费，只发送获准使用的材料。    agents.py · 53-58   换行  复制     def chat_model(live):\n    if not live:\n        return Rehearsal()\n    from langchain_openai import ChatOpenAI\n    return ChatOpenAI(model=os.environ[&quot;STUDIO_MODEL&quot;], api_key=os.environ[&quot;STUDIO_API_KEY&quot;],\n                      base_url=os.environ[&quot;STUDIO_BASE_URL&quot;], timeout=90, max_retries=1)    文本服务使用 STUDIO_BASE_URL、STUDIO_API_KEY 和 STUDIO_MODEL，须支持工具调用与文本形式的 JSON 回复。图像服务使用 STUDIO_IMAGE_URL、STUDIO_IMAGE_KEY 和 STUDIO_IMAGE_MODEL，须支持 images.generate 并返回 b64_json。两者都填写 API 基础地址。密钥不要放进网页、仓库和样稿。    终端   换行  复制     python studio.py start --brief newsroom.json --live      终端   换行  复制     python studio.py start --brief newsroom.json --art      终端   换行  复制     python studio.py start &quot;调研最近一周 AI Agent 领域的热点，选择最值得传播的选题，制作一套自媒体发布素材。&quot; --online --live --art    按失败位置排查一次交稿     现象  先检查    窗口内不足两条链接  查询词、时间窗、订阅源状态    缺少工具回执  聊天服务是否支持 Tool Calling    JSON 无法解析或字段不匹配  最后一条消息、返回类型和数组长度    漏掉来源 A 或 B  引用的原句、标点与编号    中文乱码或没有封面  字体路径、图像模型和接口返回格式     在线检索的结果会随时间变化。评估模型时先把材料定下来，用同一份 --brief 比较模板与真实模型，避免把选题差异算到模型头上。失败也要保留日志，修正输入或配置后用新任务重试。  让编辑做一次盲评  分别用三份随包简报做对照，每个模式各跑三轮。打乱稿件顺序，记录每次能否一次进入待审、有几处无来源判断、几分钟能改到可用、实际调用费用是多少。首轮通过率的分母要包含失败的任务。读稿时把模板复用和真正的内容贡献分开记录。    终端   换行  复制     python -m unittest -v    这组自动化测试覆盖排序去重、错误来源、并行汇合、字幕时间、图片尺寸、文件替换与跨进程审稿。图像接口用模拟数据验证。测试不会替你测出外部模型的真实效果。  最后做一个新的个人选题。找两份可核对的材料，写一份独立简报，保留初稿、编辑修改和归档包。对照两版内容，写下下一轮最值得改进的一项。这样得到的改动依据，比单看一张漂亮封面更有价值。   验收标准 能解释每个开关发出了什么请求，并从输入追溯到最终 ZIP。评测时分开报告流程通过率、事实问题和编辑耗时。    排查与思考 为什么没有一个可以直接公布的模型排行榜？  不同服务、提示词、素材和编辑标准会改变结果。本项目提供同一套可复查的输入和验收方式，真实评分需要在指定模型和相同条件下实际测量。  "}];
const samples=[
  {
    "key": "news",
    "title": "AI 编辑部",
    "draft": {
      "title": "AI 写完了，谁来按发布键？",
      "article": "## 先看现场\n\n编辑已经关掉电脑，第二天才发现标题里的单位写错了。 [B]\n\n把发布按钮放在工作流的哪一步，才能让人有机会改掉这个错？\n\n标题里的一个量词很容易被忽略。它可能在编辑台上只占一格，到了读者眼里却改变了整篇报道的意思。想象你拿到一张借阅表，表里每一行对应一本书。同一个人可以占好几行。把行数直接写成读者数，计算器算得再准也救不了这条标题。\n\n## 原始记录能证明什么\n\n试编的 36 份草稿中，有 9 份在复核时修改了标题。 [A]\n\n这里记下的是改过标题的稿件数。有的改动可能仅仅是调整语气。要判断模型的事实错误率，还得逐条标注改动原因，区分错引、歧义和表达偏好。如果跳过这一步，连评估模型的那份报告也可能写错。\n\n## 换个角度读这份记录\n\n值班编辑把“借阅人数”改回了“借阅册数”，原始记录里没有借阅人数。 [B]\n\n我的做法是把预览留在确认按钮之前。原始记录放在左边，标题和口播放在右边。先圈出所有表示数量的词，再沿着来源标记回查。标题改完，重新打开封面和短帖。只要还有一个地方沿用旧标题，这一轮就不能交付。\n\n## 动手核对\n\n把你最不放心的一句话圈出来。谁能找到原始记录，谁又有权点下发布？",
      "post": "把发布按钮放在工作流的哪一步，才能让人有机会改掉这个错？\n\n试编的 36 份草稿中，有 9 份在复核时修改了标题。 [A]\n\n值班编辑把“借阅人数”改回了“借阅册数”，原始记录里没有借阅人数。 [B]\n\n把你最不放心的一句话圈出来。谁能找到原始记录，谁又有权点下发布？",
      "shots": [
        {
          "camera": "近景推入",
          "visual": "先亮出选题，停在问号上",
          "voice": "把发布按钮放在工作流的哪一步，才能让人有机会改掉这个错？",
          "seconds": 7
        },
        {
          "camera": "中景横移",
          "visual": "展示工作台与记录，隐藏个人信息",
          "voice": "编辑已经关掉电脑，第二天才发现标题里的单位写错了。 [B]",
          "seconds": 8
        },
        {
          "camera": "俯拍定格",
          "visual": "放大材料 A，逐行标出关键词",
          "voice": "试编的 36 份草稿中，有 9 份在复核时修改了标题。 [A]",
          "seconds": 8
        },
        {
          "camera": "特写切换",
          "visual": "翻到材料 B，给原句留出阅读时间",
          "voice": "值班编辑把“借阅人数”改回了“借阅册数”，原始记录里没有借阅人数。 [B]",
          "seconds": 10
        },
        {
          "camera": "左右分屏",
          "visual": "左侧保留原话，右侧列出待核对的问题",
          "voice": "先看原文说了什么，再想想，我们有没有替它多说了一句？",
          "seconds": 7
        },
        {
          "camera": "镜头拉远",
          "visual": "收在提问卡，给观众留出思考时间",
          "voice": "把你最不放心的一句话圈出来。谁能找到原始记录，谁又有权点下发布？",
          "seconds": 8
        }
      ],
      "design": {
        "palette": "pine",
        "prompt": "复古印刷风静物，纸张与编辑铅笔，墨绿和橙色，主题为AI 写完了，谁来按发布键？"
      },
      "channels": {
        "wechat": {
          "headline": "从一份原始记录说起",
          "summary": "把发布按钮放在工作流的哪一步，才能让人有机会改掉这个错？",
          "copy": "从这份记录开始，看看哪些结论可以写进标题。",
          "tags": [
            "#AIAgent",
            "#深度阅读"
          ]
        },
        "xiaohongshu": {
          "headline": "先收藏这份核查笔记",
          "summary": "读完再存下这份核对笔记",
          "copy": "把发布按钮放在工作流的哪一步，才能让人有机会改掉这个错？\n\n试编的 36 份草稿中，有 9 份在复核时修改了标题。 [A]\n\n值班编辑把“借阅人数”改回了“借阅册数”，原始记录里没有借阅人数。 [B]\n\n把你最不放心的一句话圈出来。谁能找到原始记录，谁又有权点下发布？",
          "tags": [
            "#AIAgent",
            "#实用笔记"
          ]
        },
        "douyin": {
          "headline": "这个细节你注意到了吗？",
          "summary": "把关键证据摆到镜头前",
          "copy": "把发布按钮放在工作流的哪一步，才能让人有机会改掉这个错？\n把你最不放心的一句话圈出来。谁能找到原始记录，谁又有权点下发布？",
          "tags": [
            "#AIAgent",
            "#视频观察"
          ]
        },
        "bilibili": {
          "headline": "逐镜拆解背后的证据",
          "summary": "从素材到结论的完整拆解",
          "copy": "本期从「AI Agent」说起。\n编辑已经关掉电脑，第二天才发现标题里的单位写错了。\n把你最不放心的一句话圈出来。谁能找到原始记录，谁又有权点下发布？",
          "tags": [
            "#AIAgent",
            "#知识分享"
          ]
        }
      }
    },
    "plan": {
      "audience": "第一次把 AI 接进工作流的内容编辑",
      "hook": "把发布按钮放在工作流的哪一步，才能让人有机会改掉这个错？",
      "outline": [
        "先看现场",
        "原始记录能证明什么",
        "换个角度读这份记录",
        "动手核对"
      ],
      "boundary": "区分材料里的事实、作者的推断和需要读者亲自验证的部分。"
    },
    "research": "# 调研记录 · AI Agent\n\n虚构编辑实验\n\n首选《AI Agent 人工审稿》，相关度、时效、讨论分分别为 [45.0, 25.0, 24.3]。\n\n两条记录是否独立？哪条结论还缺少原始材料？\n\n## AI Agent 人工审稿\n\n模拟 · 94.3\n\n2026-12-16T08:36:00+00:00 · https://demo.invalid/0\n\n积分 80 · 评论 24 \n\n## AI Agent 资料检索\n\n模拟 · 87.95\n\n2026-12-15T08:36:00+00:00 · https://demo.invalid/1\n\n积分 55 · 评论 9 \n\n## AI Agent 工具调用\n\n模拟 · 80.34\n\n2026-12-14T08:36:00+00:00 · https://demo.invalid/2\n\n积分 20 · 评论 6 \n\n[A] 虚构编辑部 · 试编清单\n\n[B] 虚构编辑部 · 值班手记\n",
    "video": "# AI 写完了，谁来按发布键？ · 预估 48 秒\n\n## 00:00:00 – 00:00:07 · 近景推入\n\n画面　先亮出选题，停在问号上\n\n口播　把发布按钮放在工作流的哪一步，才能让人有机会改掉这个错？\n\n## 00:00:07 – 00:00:15 · 中景横移\n\n画面　展示工作台与记录，隐藏个人信息\n\n口播　编辑已经关掉电脑，第二天才发现标题里的单位写错了。 [B]\n\n## 00:00:15 – 00:00:23 · 俯拍定格\n\n画面　放大材料 A，逐行标出关键词\n\n口播　试编的 36 份草稿中，有 9 份在复核时修改了标题。 [A]\n\n## 00:00:23 – 00:00:33 · 特写切换\n\n画面　翻到材料 B，给原句留出阅读时间\n\n口播　值班编辑把“借阅人数”改回了“借阅册数”，原始记录里没有借阅人数。 [B]\n\n## 00:00:33 – 00:00:40 · 左右分屏\n\n画面　左侧保留原话，右侧列出待核对的问题\n\n口播　先看原文说了什么，再想想，我们有没有替它多说了一句？\n\n## 00:00:40 – 00:00:48 · 镜头拉远\n\n画面　收在提问卡，给观众留出思考时间\n\n口播　把你最不放心的一句话圈出来。谁能找到原始记录，谁又有权点下发布？\n\n[A] 虚构编辑部 · 试编清单\n\n[B] 虚构编辑部 · 值班手记\n",
    "review": "# 交付前复核\n\n字段、来源标记和新增数字检查通过。仍需核实主语与单位。\n\n对照 A、B 阅读所有文案，核实因果关系、授权和封面文字，再试读口播。\n\n[A] 虚构编辑部 · 试编清单\n\n[B] 虚构编辑部 · 值班手记\n",
    "srt": "1\n00:00:00,000 --> 00:00:03,500\n把发布按钮放在工作流的哪一步，才\n\n2\n00:00:03,500 --> 00:00:07,000\n能让人有机会改掉这个错？\n\n3\n00:00:07,000 --> 00:00:11,000\n编辑已经关掉电脑，第二天才发现标\n\n4\n00:00:11,000 --> 00:00:15,000\n题里的单位写错了。\n\n5\n00:00:15,000 --> 00:00:19,000\n试编的 36 份草稿中，有 9 \n\n6\n00:00:19,000 --> 00:00:23,000\n份在复核时修改了标题。\n\n7\n00:00:23,000 --> 00:00:26,333\n值班编辑把“借阅人数”改回了“借\n\n8\n00:00:26,333 --> 00:00:29,667\n阅册数”，原始记录里没有借阅人数\n\n9\n00:00:29,667 --> 00:00:33,000\n。\n\n10\n00:00:33,000 --> 00:00:36,500\n先看原文说了什么，再想想，我们有\n\n11\n00:00:36,500 --> 00:00:40,000\n没有替它多说了一句？\n\n12\n00:00:40,000 --> 00:00:44,000\n把你最不放心的一句话圈出来。谁能\n\n13\n00:00:44,000 --> 00:00:48,000\n找到原始记录，谁又有权点下发布？\n",
    "publish": {
      "bilibili": "# AI 写完了，谁来按发布键？\n\n备选标题　逐镜拆解背后的证据\n\nB站 · 封面 covers/wide.png\n\n摘要　从素材到结论的完整拆解\n\n本期从「AI Agent」说起。\n编辑已经关掉电脑，第二天才发现标题里的单位写错了。\n把你最不放心的一句话圈出来。谁能找到原始记录，谁又有权点下发布？\n\n#AIAgent #知识分享\n\n[A] 虚构编辑部 · 试编清单\n\n[B] 虚构编辑部 · 值班手记\n",
      "douyin": "# AI 写完了，谁来按发布键？\n\n备选标题　这个细节你注意到了吗？\n\n抖音 · 封面 covers/story.png\n\n摘要　把关键证据摆到镜头前\n\n把发布按钮放在工作流的哪一步，才能让人有机会改掉这个错？\n把你最不放心的一句话圈出来。谁能找到原始记录，谁又有权点下发布？\n\n#AIAgent #视频观察\n\n[A] 虚构编辑部 · 试编清单\n\n[B] 虚构编辑部 · 值班手记\n",
      "wechat": "# AI 写完了，谁来按发布键？\n\n备选标题　从一份原始记录说起\n\n公众号 · 封面 covers/wide.png\n\n摘要　把发布按钮放在工作流的哪一步，才能让人有机会改掉这个错？\n\n从这份记录开始，看看哪些结论可以写进标题。\n\n## 先看现场\n\n编辑已经关掉电脑，第二天才发现标题里的单位写错了。 [B]\n\n把发布按钮放在工作流的哪一步，才能让人有机会改掉这个错？\n\n标题里的一个量词很容易被忽略。它可能在编辑台上只占一格，到了读者眼里却改变了整篇报道的意思。想象你拿到一张借阅表，表里每一行对应一本书。同一个人可以占好几行。把行数直接写成读者数，计算器算得再准也救不了这条标题。\n\n## 原始记录能证明什么\n\n试编的 36 份草稿中，有 9 份在复核时修改了标题。 [A]\n\n这里记下的是改过标题的稿件数。有的改动可能仅仅是调整语气。要判断模型的事实错误率，还得逐条标注改动原因，区分错引、歧义和表达偏好。如果跳过这一步，连评估模型的那份报告也可能写错。\n\n## 换个角度读这份记录\n\n值班编辑把“借阅人数”改回了“借阅册数”，原始记录里没有借阅人数。 [B]\n\n我的做法是把预览留在确认按钮之前。原始记录放在左边，标题和口播放在右边。先圈出所有表示数量的词，再沿着来源标记回查。标题改完，重新打开封面和短帖。只要还有一个地方沿用旧标题，这一轮就不能交付。\n\n## 动手核对\n\n把你最不放心的一句话圈出来。谁能找到原始记录，谁又有权点下发布？\n\n#AIAgent #深度阅读\n\n[A] 虚构编辑部 · 试编清单\n\n[B] 虚构编辑部 · 值班手记\n",
      "xiaohongshu": "# AI 写完了，谁来按发布键？\n\n备选标题　先收藏这份核查笔记\n\n小红书 · 封面 covers/note.png\n\n摘要　读完再存下这份核对笔记\n\n把发布按钮放在工作流的哪一步，才能让人有机会改掉这个错？\n\n试编的 36 份草稿中，有 9 份在复核时修改了标题。 [A]\n\n值班编辑把“借阅人数”改回了“借阅册数”，原始记录里没有借阅人数。 [B]\n\n把你最不放心的一句话圈出来。谁能找到原始记录，谁又有权点下发布？\n\n#AIAgent #实用笔记\n\n[A] 虚构编辑部 · 试编清单\n\n[B] 虚构编辑部 · 值班手记\n"
    }
  },
  {
    "key": "launch",
    "title": "产品试用",
    "draft": {
      "title": "剪辑师的撤销键，终于回来了",
      "article": "## 先看现场\n\n试用会上，剪辑师把一整条字幕拖出了时间轴。 [B]\n\n一次误操作后，用户还能不能放心继续探索？\n\n把任务清单和观察笔记摆在一起。前者能回答有没有完成，后者才可能告诉我们操作时遇到了什么。\n\n## 原始记录能证明什么\n\n本次试用共邀请 24 位创作者，其中 18 位完成了剪辑任务。 [A]\n\n完成任务不等于认可产品。没有完成的人也不一定遇到了同一个问题。只看清单，很容易替没说话的人下结论。\n\n## 换个角度读这份记录\n\n现场有人主动试了撤销，再去尝试更复杂的剪辑。 [B]\n\n下一轮试用，可以让参与者回放自己的操作，指出最犹豫的地方。先记录动作，再询问理由，别急着把功能名写进问题。\n\n## 动手核对\n\n下次试用时，可以记录自己在哪一步最想按撤销。你会把这个按钮放在哪里？",
      "post": "一次误操作后，用户还能不能放心继续探索？\n\n本次试用共邀请 24 位创作者，其中 18 位完成了剪辑任务。 [A]\n\n现场有人主动试了撤销，再去尝试更复杂的剪辑。 [B]\n\n下次试用时，可以记录自己在哪一步最想按撤销。你会把这个按钮放在哪里？",
      "shots": [
        {
          "camera": "近景推入",
          "visual": "先亮出选题，停在问号上",
          "voice": "一次误操作后，用户还能不能放心继续探索？",
          "seconds": 6
        },
        {
          "camera": "中景横移",
          "visual": "展示工作台与记录，隐藏个人信息",
          "voice": "试用会上，剪辑师把一整条字幕拖出了时间轴。 [B]",
          "seconds": 7
        },
        {
          "camera": "俯拍定格",
          "visual": "放大材料 A，逐行标出关键词",
          "voice": "本次试用共邀请 24 位创作者，其中 18 位完成了剪辑任务。 [A]",
          "seconds": 9
        },
        {
          "camera": "特写切换",
          "visual": "翻到材料 B，给原句留出阅读时间",
          "voice": "现场有人主动试了撤销，再去尝试更复杂的剪辑。 [B]",
          "seconds": 7
        },
        {
          "camera": "左右分屏",
          "visual": "左侧保留原话，右侧列出待核对的问题",
          "voice": "先看原文说了什么，再想想，我们有没有替它多说了一句？",
          "seconds": 7
        },
        {
          "camera": "镜头拉远",
          "visual": "收在提问卡，给观众留出思考时间",
          "voice": "下次试用时，可以记录自己在哪一步最想按撤销。你会把这个按钮放在哪里？",
          "seconds": 9
        }
      ],
      "design": {
        "palette": "ink",
        "prompt": "复古印刷风静物，纸张与编辑铅笔，墨绿和橙色，主题为剪辑师的撤销键，终于回来了"
      },
      "channels": {
        "wechat": {
          "headline": "从一份原始记录说起",
          "summary": "一次误操作后，用户还能不能放心继续探索？",
          "copy": "从这份记录开始，看看哪些结论可以写进标题。",
          "tags": [
            "#产品观察",
            "#深度阅读"
          ]
        },
        "xiaohongshu": {
          "headline": "先收藏这份核查笔记",
          "summary": "读完再存下这份核对笔记",
          "copy": "一次误操作后，用户还能不能放心继续探索？\n\n本次试用共邀请 24 位创作者，其中 18 位完成了剪辑任务。 [A]\n\n现场有人主动试了撤销，再去尝试更复杂的剪辑。 [B]\n\n下次试用时，可以记录自己在哪一步最想按撤销。你会把这个按钮放在哪里？",
          "tags": [
            "#产品观察",
            "#实用笔记"
          ]
        },
        "douyin": {
          "headline": "这个细节你注意到了吗？",
          "summary": "把关键证据摆到镜头前",
          "copy": "一次误操作后，用户还能不能放心继续探索？\n下次试用时，可以记录自己在哪一步最想按撤销。你会把这个按钮放在哪里？",
          "tags": [
            "#产品观察",
            "#视频观察"
          ]
        },
        "bilibili": {
          "headline": "逐镜拆解背后的证据",
          "summary": "从素材到结论的完整拆解",
          "copy": "本期从「产品观察」说起。\n试用会上，剪辑师把一整条字幕拖出了时间轴。\n下次试用时，可以记录自己在哪一步最想按撤销。你会把这个按钮放在哪里？",
          "tags": [
            "#产品观察",
            "#知识分享"
          ]
        }
      }
    },
    "plan": {
      "audience": "视频创作者",
      "hook": "一次误操作后，用户还能不能放心继续探索？",
      "outline": [
        "先看现场",
        "原始记录能证明什么",
        "换个角度读这份记录",
        "动手核对"
      ],
      "boundary": "区分材料里的事实、作者的推断和需要读者亲自验证的部分。"
    },
    "research": "# 调研记录 · 剪辑师的撤销键，终于回来了\n\n虚构产品发布练习\n\n编辑指定选题\n\n两条记录是否独立？哪条结论还缺少原始材料？\n\n## 剪辑师的撤销键，终于回来了\n\n虚构内测签到与任务记录 · 指定选题\n\n[A] 虚构内测签到与任务记录\n\n[B] 虚构观察笔记\n",
    "video": "# 剪辑师的撤销键，终于回来了 · 预估 45 秒\n\n## 00:00:00 – 00:00:06 · 近景推入\n\n画面　先亮出选题，停在问号上\n\n口播　一次误操作后，用户还能不能放心继续探索？\n\n## 00:00:06 – 00:00:13 · 中景横移\n\n画面　展示工作台与记录，隐藏个人信息\n\n口播　试用会上，剪辑师把一整条字幕拖出了时间轴。 [B]\n\n## 00:00:13 – 00:00:22 · 俯拍定格\n\n画面　放大材料 A，逐行标出关键词\n\n口播　本次试用共邀请 24 位创作者，其中 18 位完成了剪辑任务。 [A]\n\n## 00:00:22 – 00:00:29 · 特写切换\n\n画面　翻到材料 B，给原句留出阅读时间\n\n口播　现场有人主动试了撤销，再去尝试更复杂的剪辑。 [B]\n\n## 00:00:29 – 00:00:36 · 左右分屏\n\n画面　左侧保留原话，右侧列出待核对的问题\n\n口播　先看原文说了什么，再想想，我们有没有替它多说了一句？\n\n## 00:00:36 – 00:00:45 · 镜头拉远\n\n画面　收在提问卡，给观众留出思考时间\n\n口播　下次试用时，可以记录自己在哪一步最想按撤销。你会把这个按钮放在哪里？\n\n[A] 虚构内测签到与任务记录\n\n[B] 虚构观察笔记\n",
    "review": "# 交付前复核\n\n字段、来源标记和新增数字检查通过。仍需核实主语与单位。\n\n对照 A、B 阅读所有文案，核实因果关系、授权和封面文字，再试读口播。\n\n[A] 虚构内测签到与任务记录\n\n[B] 虚构观察笔记\n",
    "srt": "1\n00:00:00,000 --> 00:00:03,000\n一次误操作后，用户还能不能放心继\n\n2\n00:00:03,000 --> 00:00:06,000\n续探索？\n\n3\n00:00:06,000 --> 00:00:09,500\n试用会上，剪辑师把一整条字幕拖出\n\n4\n00:00:09,500 --> 00:00:13,000\n了时间轴。\n\n5\n00:00:13,000 --> 00:00:17,500\n本次试用共邀请 24 位创作者，\n\n6\n00:00:17,500 --> 00:00:22,000\n其中 18 位完成了剪辑任务。\n\n7\n00:00:22,000 --> 00:00:25,500\n现场有人主动试了撤销，再去尝试更\n\n8\n00:00:25,500 --> 00:00:29,000\n复杂的剪辑。\n\n9\n00:00:29,000 --> 00:00:32,500\n先看原文说了什么，再想想，我们有\n\n10\n00:00:32,500 --> 00:00:36,000\n没有替它多说了一句？\n\n11\n00:00:36,000 --> 00:00:39,000\n下次试用时，可以记录自己在哪一步\n\n12\n00:00:39,000 --> 00:00:42,000\n最想按撤销。你会把这个按钮放在哪\n\n13\n00:00:42,000 --> 00:00:45,000\n里？\n",
    "publish": {
      "bilibili": "# 剪辑师的撤销键，终于回来了\n\n备选标题　逐镜拆解背后的证据\n\nB站 · 封面 covers/wide.png\n\n摘要　从素材到结论的完整拆解\n\n本期从「产品观察」说起。\n试用会上，剪辑师把一整条字幕拖出了时间轴。\n下次试用时，可以记录自己在哪一步最想按撤销。你会把这个按钮放在哪里？\n\n#产品观察 #知识分享\n\n[A] 虚构内测签到与任务记录\n\n[B] 虚构观察笔记\n",
      "douyin": "# 剪辑师的撤销键，终于回来了\n\n备选标题　这个细节你注意到了吗？\n\n抖音 · 封面 covers/story.png\n\n摘要　把关键证据摆到镜头前\n\n一次误操作后，用户还能不能放心继续探索？\n下次试用时，可以记录自己在哪一步最想按撤销。你会把这个按钮放在哪里？\n\n#产品观察 #视频观察\n\n[A] 虚构内测签到与任务记录\n\n[B] 虚构观察笔记\n",
      "wechat": "# 剪辑师的撤销键，终于回来了\n\n备选标题　从一份原始记录说起\n\n公众号 · 封面 covers/wide.png\n\n摘要　一次误操作后，用户还能不能放心继续探索？\n\n从这份记录开始，看看哪些结论可以写进标题。\n\n## 先看现场\n\n试用会上，剪辑师把一整条字幕拖出了时间轴。 [B]\n\n一次误操作后，用户还能不能放心继续探索？\n\n把任务清单和观察笔记摆在一起。前者能回答有没有完成，后者才可能告诉我们操作时遇到了什么。\n\n## 原始记录能证明什么\n\n本次试用共邀请 24 位创作者，其中 18 位完成了剪辑任务。 [A]\n\n完成任务不等于认可产品。没有完成的人也不一定遇到了同一个问题。只看清单，很容易替没说话的人下结论。\n\n## 换个角度读这份记录\n\n现场有人主动试了撤销，再去尝试更复杂的剪辑。 [B]\n\n下一轮试用，可以让参与者回放自己的操作，指出最犹豫的地方。先记录动作，再询问理由，别急着把功能名写进问题。\n\n## 动手核对\n\n下次试用时，可以记录自己在哪一步最想按撤销。你会把这个按钮放在哪里？\n\n#产品观察 #深度阅读\n\n[A] 虚构内测签到与任务记录\n\n[B] 虚构观察笔记\n",
      "xiaohongshu": "# 剪辑师的撤销键，终于回来了\n\n备选标题　先收藏这份核查笔记\n\n小红书 · 封面 covers/note.png\n\n摘要　读完再存下这份核对笔记\n\n一次误操作后，用户还能不能放心继续探索？\n\n本次试用共邀请 24 位创作者，其中 18 位完成了剪辑任务。 [A]\n\n现场有人主动试了撤销，再去尝试更复杂的剪辑。 [B]\n\n下次试用时，可以记录自己在哪一步最想按撤销。你会把这个按钮放在哪里？\n\n#产品观察 #实用笔记\n\n[A] 虚构内测签到与任务记录\n\n[B] 虚构观察笔记\n"
    }
  },
  {
    "key": "books",
    "title": "社区换书会",
    "draft": {
      "title": "一本旧书的下一站",
      "article": "## 先看现场\n\n最后一张桌子收起来时，志愿者还在逐本翻找书签。 [B]\n\n散场之后，还有一批旧书没被带走。它们去了哪里？\n\n一本书离开桌子之后，清点表能告诉我们它去了哪里，却不会告诉我们它为什么被人选中。翻到扉页，也许还能遇见前一位读者。\n\n## 原始记录能证明什么\n\n旧书共收到 86 本，带走 61 本，剩下 25 本转入社区阅览架。 [A]\n\n表里数的是书。有人可能带走好几本，也有人只是停下来看了看。若要统计参与人数，还得另找签到记录。\n\n## 换个角度读这份记录\n\n有位读者把写给陌生人的便签留在了书里。 [B]\n\n下次换书时，可以先看看书架上的去向标记。也给想继续读这本书的人留一点线索，写下你上次翻到哪一页，又为什么停在那里。\n\n## 动手核对\n\n如果你也想试试换书，不妨给下一位读者留一句话。不必写名字，只写下愿意把书交给别人的理由。你会写什么？",
      "post": "散场之后，还有一批旧书没被带走。它们去了哪里？\n\n旧书共收到 86 本，带走 61 本，剩下 25 本转入社区阅览架。 [A]\n\n有位读者把写给陌生人的便签留在了书里。 [B]\n\n如果你也想试试换书，不妨给下一位读者留一句话。不必写名字，只写下愿意把书交给别人的理由。你会写什么？",
      "shots": [
        {
          "camera": "近景推入",
          "visual": "先亮出选题，停在问号上",
          "voice": "散场之后，还有一批旧书没被带走。它们去了哪里？",
          "seconds": 6
        },
        {
          "camera": "中景横移",
          "visual": "展示工作台与记录，隐藏个人信息",
          "voice": "最后一张桌子收起来时，志愿者还在逐本翻找书签。 [B]",
          "seconds": 7
        },
        {
          "camera": "俯拍定格",
          "visual": "放大材料 A，逐行标出关键词",
          "voice": "旧书共收到 86 本，带走 61 本，剩下 25 本转入社区阅览架。 [A]",
          "seconds": 10
        },
        {
          "camera": "特写切换",
          "visual": "翻到材料 B，给原句留出阅读时间",
          "voice": "有位读者把写给陌生人的便签留在了书里。 [B]",
          "seconds": 6
        },
        {
          "camera": "左右分屏",
          "visual": "左侧保留原话，右侧列出待核对的问题",
          "voice": "先看原文说了什么，再想想，我们有没有替它多说了一句？",
          "seconds": 7
        },
        {
          "camera": "镜头拉远",
          "visual": "收在提问卡，给观众留出思考时间",
          "voice": "如果你也想试试换书，不妨给下一位读者留一句话。不必写名字，只写下愿意把书交给别人的理由。你会写什么？",
          "seconds": 13
        }
      ],
      "design": {
        "palette": "clay",
        "prompt": "复古印刷风静物，纸张与编辑铅笔，墨绿和橙色，主题为一本旧书的下一站"
      },
      "channels": {
        "wechat": {
          "headline": "从一份原始记录说起",
          "summary": "散场之后，还有一批旧书没被带走。它们去了哪里？",
          "copy": "从这份记录开始，看看哪些结论可以写进标题。",
          "tags": [
            "#社区换书",
            "#深度阅读"
          ]
        },
        "xiaohongshu": {
          "headline": "先收藏这份核查笔记",
          "summary": "读完再存下这份核对笔记",
          "copy": "散场之后，还有一批旧书没被带走。它们去了哪里？\n\n旧书共收到 86 本，带走 61 本，剩下 25 本转入社区阅览架。 [A]\n\n有位读者把写给陌生人的便签留在了书里。 [B]\n\n如果你也想试试换书，不妨给下一位读者留一句话。不必写名字，只写下愿意把书交给别人的理由。你会写什么？",
          "tags": [
            "#社区换书",
            "#实用笔记"
          ]
        },
        "douyin": {
          "headline": "这个细节你注意到了吗？",
          "summary": "把关键证据摆到镜头前",
          "copy": "散场之后，还有一批旧书没被带走。它们去了哪里？\n如果你也想试试换书，不妨给下一位读者留一句话。不必写名字，只写下愿意把书交给别人的理由。你会写什么？",
          "tags": [
            "#社区换书",
            "#视频观察"
          ]
        },
        "bilibili": {
          "headline": "逐镜拆解背后的证据",
          "summary": "从素材到结论的完整拆解",
          "copy": "本期从「社区换书」说起。\n最后一张桌子收起来时，志愿者还在逐本翻找书签。\n如果你也想试试换书，不妨给下一位读者留一句话。不必写名字，只写下愿意把书交给别人的理由。你会写什么？",
          "tags": [
            "#社区换书",
            "#知识分享"
          ]
        }
      }
    },
    "plan": {
      "audience": "第一次参加换书活动的读者",
      "hook": "散场之后，还有一批旧书没被带走。它们去了哪里？",
      "outline": [
        "先看现场",
        "原始记录能证明什么",
        "换个角度读这份记录",
        "动手核对"
      ],
      "boundary": "区分材料里的事实、作者的推断和需要读者亲自验证的部分。"
    },
    "research": "# 调研记录 · 一本旧书的下一站\n\n虚构教学样本\n\n编辑指定选题\n\n两条记录是否独立？哪条结论还缺少原始材料？\n\n## 一本旧书的下一站\n\n虚构活动清点表 · 指定选题\n\n[A] 虚构活动清点表\n\n[B] 虚构志愿者记录\n",
    "video": "# 一本旧书的下一站 · 预估 49 秒\n\n## 00:00:00 – 00:00:06 · 近景推入\n\n画面　先亮出选题，停在问号上\n\n口播　散场之后，还有一批旧书没被带走。它们去了哪里？\n\n## 00:00:06 – 00:00:13 · 中景横移\n\n画面　展示工作台与记录，隐藏个人信息\n\n口播　最后一张桌子收起来时，志愿者还在逐本翻找书签。 [B]\n\n## 00:00:13 – 00:00:23 · 俯拍定格\n\n画面　放大材料 A，逐行标出关键词\n\n口播　旧书共收到 86 本，带走 61 本，剩下 25 本转入社区阅览架。 [A]\n\n## 00:00:23 – 00:00:29 · 特写切换\n\n画面　翻到材料 B，给原句留出阅读时间\n\n口播　有位读者把写给陌生人的便签留在了书里。 [B]\n\n## 00:00:29 – 00:00:36 · 左右分屏\n\n画面　左侧保留原话，右侧列出待核对的问题\n\n口播　先看原文说了什么，再想想，我们有没有替它多说了一句？\n\n## 00:00:36 – 00:00:49 · 镜头拉远\n\n画面　收在提问卡，给观众留出思考时间\n\n口播　如果你也想试试换书，不妨给下一位读者留一句话。不必写名字，只写下愿意把书交给别人的理由。你会写什么？\n\n[A] 虚构活动清点表\n\n[B] 虚构志愿者记录\n",
    "review": "# 交付前复核\n\n字段、来源标记和新增数字检查通过。仍需核实主语与单位。\n\n对照 A、B 阅读所有文案，核实因果关系、授权和封面文字，再试读口播。\n\n[A] 虚构活动清点表\n\n[B] 虚构志愿者记录\n",
    "srt": "1\n00:00:00,000 --> 00:00:03,000\n散场之后，还有一批旧书没被带走。\n\n2\n00:00:03,000 --> 00:00:06,000\n它们去了哪里？\n\n3\n00:00:06,000 --> 00:00:09,500\n最后一张桌子收起来时，志愿者还在\n\n4\n00:00:09,500 --> 00:00:13,000\n逐本翻找书签。\n\n5\n00:00:13,000 --> 00:00:16,333\n旧书共收到 86 本，带走 61\n\n6\n00:00:16,333 --> 00:00:19,667\n 本，剩下 25 本转入社区阅览\n\n7\n00:00:19,667 --> 00:00:23,000\n架。\n\n8\n00:00:23,000 --> 00:00:26,000\n有位读者把写给陌生人的便签留在了\n\n9\n00:00:26,000 --> 00:00:29,000\n书里。\n\n10\n00:00:29,000 --> 00:00:32,500\n先看原文说了什么，再想想，我们有\n\n11\n00:00:32,500 --> 00:00:36,000\n没有替它多说了一句？\n\n12\n00:00:36,000 --> 00:00:39,250\n如果你也想试试换书，不妨给下一位\n\n13\n00:00:39,250 --> 00:00:42,500\n读者留一句话。不必写名字，只写下\n\n14\n00:00:42,500 --> 00:00:45,750\n愿意把书交给别人的理由。你会写什\n\n15\n00:00:45,750 --> 00:00:49,000\n么？\n",
    "publish": {
      "bilibili": "# 一本旧书的下一站\n\n备选标题　逐镜拆解背后的证据\n\nB站 · 封面 covers/wide.png\n\n摘要　从素材到结论的完整拆解\n\n本期从「社区换书」说起。\n最后一张桌子收起来时，志愿者还在逐本翻找书签。\n如果你也想试试换书，不妨给下一位读者留一句话。不必写名字，只写下愿意把书交给别人的理由。你会写什么？\n\n#社区换书 #知识分享\n\n[A] 虚构活动清点表\n\n[B] 虚构志愿者记录\n",
      "douyin": "# 一本旧书的下一站\n\n备选标题　这个细节你注意到了吗？\n\n抖音 · 封面 covers/story.png\n\n摘要　把关键证据摆到镜头前\n\n散场之后，还有一批旧书没被带走。它们去了哪里？\n如果你也想试试换书，不妨给下一位读者留一句话。不必写名字，只写下愿意把书交给别人的理由。你会写什么？\n\n#社区换书 #视频观察\n\n[A] 虚构活动清点表\n\n[B] 虚构志愿者记录\n",
      "wechat": "# 一本旧书的下一站\n\n备选标题　从一份原始记录说起\n\n公众号 · 封面 covers/wide.png\n\n摘要　散场之后，还有一批旧书没被带走。它们去了哪里？\n\n从这份记录开始，看看哪些结论可以写进标题。\n\n## 先看现场\n\n最后一张桌子收起来时，志愿者还在逐本翻找书签。 [B]\n\n散场之后，还有一批旧书没被带走。它们去了哪里？\n\n一本书离开桌子之后，清点表能告诉我们它去了哪里，却不会告诉我们它为什么被人选中。翻到扉页，也许还能遇见前一位读者。\n\n## 原始记录能证明什么\n\n旧书共收到 86 本，带走 61 本，剩下 25 本转入社区阅览架。 [A]\n\n表里数的是书。有人可能带走好几本，也有人只是停下来看了看。若要统计参与人数，还得另找签到记录。\n\n## 换个角度读这份记录\n\n有位读者把写给陌生人的便签留在了书里。 [B]\n\n下次换书时，可以先看看书架上的去向标记。也给想继续读这本书的人留一点线索，写下你上次翻到哪一页，又为什么停在那里。\n\n## 动手核对\n\n如果你也想试试换书，不妨给下一位读者留一句话。不必写名字，只写下愿意把书交给别人的理由。你会写什么？\n\n#社区换书 #深度阅读\n\n[A] 虚构活动清点表\n\n[B] 虚构志愿者记录\n",
      "xiaohongshu": "# 一本旧书的下一站\n\n备选标题　先收藏这份核查笔记\n\n小红书 · 封面 covers/note.png\n\n摘要　读完再存下这份核对笔记\n\n散场之后，还有一批旧书没被带走。它们去了哪里？\n\n旧书共收到 86 本，带走 61 本，剩下 25 本转入社区阅览架。 [A]\n\n有位读者把写给陌生人的便签留在了书里。 [B]\n\n如果你也想试试换书，不妨给下一位读者留一句话。不必写名字，只写下愿意把书交给别人的理由。你会写什么？\n\n#社区换书 #实用笔记\n\n[A] 虚构活动清点表\n\n[B] 虚构志愿者记录\n"
    }
  }
]
;
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const root=document.documentElement,id=Number(document.body.dataset.chapter);
$('#theme').onclick=()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';try{localStorage.dfTheme=root.dataset.theme}catch{}};
const dialog=$('dialog'),q=$('#q');
function find(){
 const terms=q.value.trim().toLowerCase().split(/\s+/);
 const hits=book.filter(c=>terms.every(term=>[c.no,c.title,c.desc,c.words].join(' ').toLowerCase().includes(term)));
 $('#hits').replaceChildren(...hits.map(c=>{const a=document.createElement('a');a.href=c.url;a.textContent=c.no+'　'+c.title;return a}));
 if(!hits.length)$('#hits').textContent='没有找到相关章节，试试「工具」或「StateGraph」。';
}
$('#search').onclick=()=>{q.value='';find();dialog.showModal();q.focus()};
$('#close').onclick=()=>dialog.close();q.oninput=find;
dialog.onclick=e=>{if(e.target===dialog)dialog.close()};
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&dialog.open){e.preventDefault();dialog.close();return}
 if(e.key==='/'&&!dialog.open&&!e.metaKey&&!e.ctrlKey){e.preventDefault();$('#search').click()}
 if(e.key==='Enter'&&document.activeElement===q)$('#hits a')?.click();
});
if(!id){
 all('.filters button').forEach(b=>b.onclick=()=>{
  all('.filters button').forEach(el=>el.setAttribute('aria-pressed',el===b));
  all('.row,.part').forEach(a=>a.hidden=b.dataset.g!=='all'&&b.dataset.g!==a.dataset.g);
  $('.tabs sup').textContent=all('.row:not([hidden])').length;
 });
 try{const c=book[Number(localStorage.studioSevenLast)-1];if(c){$('#start span').textContent='继续阅读 · '+c.no;$('#start').href=c.url}}catch{}
}else{
 try{localStorage.studioSevenLast=id}catch{}
 const bar=()=>$('#progress').style.width=Math.min(100,scrollY/Math.max(1,root.scrollHeight-innerHeight)*100)+'%';
 addEventListener('scroll',bar,{passive:true});addEventListener('resize',bar);bar();
 const menu=$('aside'),here=$('aside [aria-current]');
 if(menu.clientHeight)menu.scrollTop=here.getBoundingClientRect().top-menu.getBoundingClientRect().top-menu.clientHeight/2;
}
all('.grab').forEach(b=>b.onclick=async()=>{
 const target=b.closest('figure').querySelector('code');
 try{await navigator.clipboard.writeText(target.textContent);b.textContent='已复制'}
 catch{const r=document.createRange();r.selectNodeContents(target);const sel=getSelection();sel.removeAllRanges();sel.addRange(r);b.textContent='已选中，请复制'}
 setTimeout(()=>b.textContent='复制',1800);
});
all('.fold').forEach(btn=>{
 const pre=btn.closest('figure').querySelector('pre');
 function wrap(value){
  pre.classList.toggle('soft',value);
  btn.setAttribute('aria-pressed',String(value));
  btn.textContent=value?'不换行':'换行';
 }
 wrap(innerWidth<760);
 btn.onclick=()=>wrap(!pre.classList.contains('soft'));
});
if(!id){
 let tab=2;
 function show(){
  const s=samples[$('#choose').selectedIndex],p=s.plan,d=s.draft;
  $('#headline').textContent=d.title;
  $('#bundle').href='examples/'+s.key+'.zip';
  $('#platform').hidden=tab!==6;
  const content=[s.research,'读者　'+p.audience+'\n\n切入点　'+p.hook+'\n\n'+p.outline.map((x,i)=>(i+1)+'　'+x).join('\n')+'\n\n'+p.boundary,d.article,s.video,s.srt,'',s.publish[$('#platform').value],s.review];
  const area=$('#text');area.replaceChildren();
  for(const line of content[tab].split('\n')){
   const el=document.createElement(line.startsWith('#')&&!line.includes(' #')?'strong':'span');
   el.textContent=line.replace(/^#+ /,'');area.append(el,document.createTextNode('\n'));
  }
  const covers=$('#covers');covers.hidden=tab!==5;covers.replaceChildren();
  if(tab===5){
   for(const [key,name] of [['wide','横版 · 1600 × 900'],['note','图文 · 1080 × 1440'],['story','短视频 · 1080 × 1920']]){
    const a=document.createElement('a'),img=new Image();
    img.src=a.href='examples/'+s.key+'-'+key+'.png';a.download='';img.alt=name;
    a.append(img,document.createTextNode(name+' ↓'));covers.append(a);
   }
  }
  all('.seg button').forEach((b,i)=>b.setAttribute('aria-pressed',i===tab));
 }
 all('.seg button').forEach((b,i)=>b.onclick=()=>{tab=i;show()});$('#choose').onchange=$('#platform').onchange=show;show();
}
if($('.lab')){
 const roles={writer:'writing',video:'direction',designer:'design'},buttons=all('.branches button');
 function refresh(){
  const done=buttons.filter(b=>b.disabled).map(b=>roles[b.dataset.role]);
  const wait=buttons.filter(b=>!b.disabled).map(b=>b.dataset.role);
  $('.lab output').textContent='已返回字段　'+(done.join(' + ')||'无')+'\npublisher　'+(wait.length?'还需等待 '+wait.join('、'):'稿件到齐，开始编写四个平台的发布素材');
 }
 buttons.forEach(b=>b.onclick=()=>{b.disabled=true;refresh()});
 $('.reset').onclick=()=>{buttons.forEach(b=>b.disabled=false);refresh()};
 refresh();
}
