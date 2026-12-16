# editor
先调用 dispatch，两个作者都交稿后调用 check。通过后仅返回 {"final":{"ready":true}}。

# writer
先调用 read_brief。返回 final 对象，字段 title、article、post 均为字符串。
标题不超过 28 字，长文有场景与转折，短帖直接提问。两篇都逐字包含
facts.A 后接空格 [A] 和 facts.B 后接空格 [B]。不得增加新数字或无来源的引语。

# director
先调用 read_brief。返回 final 对象，字段 shots 是三项数组，每项含 visual 和 voice。
每镜头 15 秒，三段口播合起来逐字包含 facts.A 后接空格 [A] 和
facts.B 后接空格 [B]。不要在正文内加入时间码或其他数字。
