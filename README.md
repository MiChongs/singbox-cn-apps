# singbox-cn-apps

适用于 Windows 的 sing-box 远程规则集。按进程名或域名后缀匹配，分别覆盖客户端的 IP 连接和浏览器里的应用域名。

| 应用 | 规则源 | 进程示例 | 域名示例 |
| --- | --- | --- | --- |
| QQ 音乐 | [cn-qqmusic](rules/cn-qqmusic.json) | QQMusic.exe | y.qq.com |
| 网易 UU 远程 | [cn-uu-remote](rules/cn-uu-remote.json) | GameViewerServer.exe | api.nrd.nie.163.com |
| QQ | [cn-qq](rules/cn-qq.json) | QQ.exe | im.qq.com |
| 微信 | [cn-wechat](rules/cn-wechat.json) | Weixin.exe、WeChat.exe | weixin.qq.com |
| 网易云音乐 | [cn-netease-music](rules/cn-netease-music.json) | cloudmusic.exe | music.163.com |

## 接入 sing-box Board

[example.json](example.json) 是用于合并的配置片段。请先备份当前配置，确认已有直连出站 `🇨🇳 CN` 和国内 DNS 服务器 `dns_direct`，或将示例中的标签换成自己使用的名称。

1. 将示例的五个对象追加到 `route.rule_set`。所有规则均为 `remote`，直接订阅 GitHub 上的 JSON 源文件，每天更新一次。`path` 是本地缓存位置，运行目录下的 `rule_provider` 应可写。
2. 开启 `route.find_process`。将示例中的路由规则放在全局模式、DNS 劫持和广告拦截之后，WebRTC 拦截、STUN 分流和通用代理规则之前。如果广告和 WebRTC 共用一条拦截规则，请先拆开。
3. 将示例中的 DNS 规则放在模式切换与广告拦截之后、通用代理域名之前。校验后保存并重新加载配置。

只有进入 sing-box 的流量才能由它分流。进程匹配也会影响应用内浏览器访问的第三方网站。单独在系统浏览器里打开网页时，只有列出的域名及其子域名会匹配。未按整个 qq.com 或 163.com 分流。

## 维护

编辑对应的 JSON 文件，保持进程与域名分属两条规则，确保任一条件都能命中。修改后在仓库根目录运行以下命令，需安装 Python 3 和 sing-box。

```powershell
python verify.py
```

可以用环境变量 `SING_BOX` 指定内核路径。测试会编译全部规则，核对示例引用，并检查域名匹配和误匹配。只需提交 JSON 源文件，无需发布二进制文件。

## 可选的 Windows 登录延迟处理

如果 Windows 对被拦截的 QQ 音乐启动域名反复等待 DNS 超时，且已有名为 `Ads_AWAvenue` 的远程广告规则集，可合并 [DNS 示例](qqmusic-dns.example.json)。将其中的远程源追加到 `route.rule_set`，将 DNS 规则放在原广告拦截之前。仅当 [精确域名列表](rules/qqmusic-dns.json) 和广告规则同时命中时，才对 A 查询返回 `0.0.0.0`。保持原路由拦截，不会放行这些请求。共享域名的处理也适用于其他应用对同一域名的查询。
