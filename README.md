# Filter Notes｜美国英文导购站维护手册

**当前是内容版，没有联盟收入入口。** 首页、四篇文章和编辑披露页可离线直接打开。只发布 dist 里面的文件；不要发布源码、运营记录或配置文件。无需数据库、外部字体或统计 Cookie。首页机型查询和回本计算器仅在本机运行；禁用脚本仍可查表、阅读示例及手算。

## GitHub Pages 内容版
访问 [Filter Notes](https://tangbing.github.io/filter-notes/)。源码在 main 分支，站点由 gh-pages 分支根目录的静态文件发布。此版本只链接厂家，不含付费推广。今后做联盟推广前，请先迁移到允许商业导购的托管，再启用推广链接；见 [GitHub Pages 使用限制](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)。发布此项目页时设置 `SITE_ORIGIN=https://tangbing.github.io/filter-notes` 后构建，把 dist 内容（连同空的 .nojekyll）提交到 gh-pages 分支；只修改 main 不会自动更新线上内容。

## 如何判断这次改版有没有用

[Google Search Console](https://search.google.com/search-console/) 使用网址前缀资源 `https://tangbing.github.io/filter-notes/`，只覆盖本项目。该地址使用 Google 提供的 HTML 文件验证。请保留 config 下的 Google 验证文件；按上文设置 SITE_ORIGIN 后，构建会原样复制到站点顶层，不写入站点地图。更换域名需在新域名单独验证。通过验证后在“站点地图”提交 [sitemap.xml](https://tangbing.github.io/filter-notes/sitemap.xml)，用“网址检查”逐篇确认收录状态。项目子目录的 robots.txt 不是全域爬虫规则，别把它当作已提交站点地图的凭证。

以下是根据公开提问和厂家支持资料整理的**待验证问题**，不是本站已有流量数据。对比时选择网页搜索、美国、相同时间长度，比较各页实际查询词、展示、点击和点击率。发布后先检查收录；有足够数据再对照连续两个 28 天窗口。见 [Google 网站表现报告](https://support.google.com/webmasters/answer/7576553)。

| 页面 | 读者问题与依据 | 看什么 |
| --- | --- | --- |
| fit.html | [Go Plus 能否沿用旧滤片](https://www.reddit.com/r/AeroPress/comments/1jypzld/) | 对照不同机型查询，检查读者是否能直接找到具体型号 |
| compare.html | [为什么杯底有渣](https://www.reddit.com/r/AeroPress/comments/1r89qkr/) | 区分口感对比和冲煮故障，别用同一篇抢两种搜索意图 |
| skip.html | [金属滤片值不值](https://www.reddit.com/r/AeroPress/comments/1rj5pov/) | 比较 cost、worth it 等词是否有展示；示例价仅用于演算 |
| aeropress-dripping.html | [换成金属片后流得过快](https://www.reddit.com/r/AeroPress/comments/190su32/) | 看 dripping、too fast、before pressing 等问题；按实际症状补充答案 |

搜索表现只能判断读者有没有找到页面，不能证明读者解决了问题。另找一位读者在手机上查 Go Plus、算每周两杯、判断 200 mL 水提前漏下 5 mL 是否正常。应分别得到 Standard、按示例价第 250 周、通常在厂家参照范围内。若其中一步卡住，先改对应页面。

## 本地编辑与预览
在本项目目录运行（Python 3.9+，零 pip 依赖）：

```sh
python3 build.py
python3 -m unittest discover -s tests -v
python3 -m http.server 8000 --directory dist --bind 127.0.0.1
```

浏览器打开 http://127.0.0.1:8000/ 。四篇正文分别在 content/fit.html、content/compare.html、content/skip.html、content/aeropress-dripping.html；首页在 content/index.html；布局在 build.py，样式在 assets/style.css。编辑源文件之后重建，勿只改 dist。默认不加广告、价格或营销弹窗。文章的核对日期记录的是人工检查来源的日期，不是构建日期。更新型号后重新查证，再更新该日期。

## 发布到自己的 Cloudflare
不必先买域名。可把 dist 作为纯静态文件上传到 Cloudflare；或使用本目录的静态资源配置执行以下步骤（需要你自己的账号和 Node/npm）。此项目没有代登录或部署。

1. 先运行测试和构建；用 `npx wrangler login` 登录，核对账号和项目名，再运行 `npx wrangler deploy`。记录 CLI 返回的实际 HTTPS 网址。不要选择与已有无关项目相同的名称。参见 [Cloudflare 静态站说明](https://developers.cloudflare.com/workers/static-assets/get-started/)。
2. 以该真实网址设置环境变量 SITE_ORIGIN（只含协议和域名）。在 Google Search Console 添加相同的 URL 前缀资源，选择 HTML 标记验证，把 content 属性值设为 GSC_VERIFICATION。用这两个环境变量重新运行 `python3 build.py` 并再次部署。两者是构建时参数；以后重新构建时保留它们。
3. 打开公开站首页及全部四条文章链接，检查手机排版；确认 robots.txt 的 Sitemap 地址、sitemap.xml 的六个地址都指向实际站点。回到 Search Console 完成验证，提交 sitemap.xml，检查四篇网址的收录状态。提交不等于保证收录。
4. 保留上个通过测试的 dist 副本；出现异常就重新上传上一版。更换域名时更新 SITE_ORIGIN，重新部署并在 Search Console 重新验证。不要把本地预览地址登记为联盟站点。

## 开通联盟与启用单个商品
- 四篇用于验证需求。按[美国站审核指南](https://affiliate-program.amazon.com/help/node/topic/G8TW5AE9XL2VX9VM)，约十篇扎实的原创内容是参考，不是获批保证。先扩充有价值的文章，再决定申请时间；申请后 180 天内至少三笔合格销售进入审核，个人订单不计。登记公开站点，在自己账号内完成收款设置。不要向他人提供密码、银行资料或 API 密钥。
- 对照厂家资料，确认商品确是原厂、材质正确、所选规格为 Standard 或 XL。注意同一商品页可能让用户切换规格；在 Amazon.com 选定实际变体后核对 ASIN（10 位商品标识），在自己的联盟后台为该变体生成带 tag 的完整商品链接。只核对，不要自己下单测试。
- 在 config/products.json 的 amazon_tracking_id 填自己的美国追踪 ID；在对应商品填 amazon_url、verified_asin、verified_on（实际核对日期，YYYY-MM-DD）。支持 Amazon.com 含 /dp/ASIN 的常用完整链接，不接受短链、搜索页或其他商城。校验确认的是格式与配置一致，商品真实性和账号归属由维护者核对。另一商品未核实就留空。
- 重建并测试。启用的购买链接旁显示佣金说明和 paid link，并带 rel="sponsored"；全站显示联盟身份声明。请再人工检查跳转后的型号、追踪 ID 和所选规格。未配置或校验失败的商品回退到厂家链接；“别买”一文始终没有销售按钮。见[披露要求](https://affiliate-program.amazon.com/help/node/topic/GHQNZAU6669EZS98)。
- 商品下架、变体改变或不再确定时，把该项 amazon_url 清空、重建、重新发布。站点没有实时库存或商品监控；未重新发布时旧页面不变。

## 复盘，不把点击当收入
复制 ops/monthly.example.csv 到 ops/monthly.csv（本地记录，不提交），每月记一行。Search Console 记录美国自然搜索的展示、搜索点击和各页面实际查询词（查询词可写在 notes）；联盟后台记录站点专属 tracking ID 的点击、下单/发货件数、扣除退货调整后的佣金。没有开通联盟的月份该组字段留空，不把厂家点击填入。两个后台量的是不同环节，不逐人关联，也不保证日期/时区一致。用同一口径比较趋势。

- EPC（epc_usd）＝调整后佣金 ÷ 联盟点击；零点击时留空。件数不等于订单数。销售额不是佣金。
- 现金结余（net_before_labor_usd）＝调整后佣金 − 域名、托管等实际现金成本；另记工时，不把结余当作扣除人工的利润。
- 展示少：查收录及问题是否真实。有人搜“Go Plus vs XL”：优先补对应型号说明。站内搜索流量有了、联盟点击仍少：先检查有无匹配的商品与清楚的购买入口。点击有了但没佣金：核对商品变体与追踪 ID，再看更长窗口，不用自购验证。
