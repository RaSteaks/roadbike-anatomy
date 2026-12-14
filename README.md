# 公路车解剖图鉴

中文的交互式公路车结构手册，使用 Blender 3.6.10、Three.js、GSAP、TypeScript 和 Vite。建议使用 Node 22.12 或更高的 22.x 版本与 npm 10。

## 直接启动网页服务

```sh
npm ci --omit=dev
npm start
```

访问 [http://127.0.0.1:9999/](http://127.0.0.1:9999/)。启动时 Vite 在内存中编译一次，服务直接从 `public/` 读取 GLB、WebP 和 PNG，不读写 `dist/`，无需 Blender。可通过环境变量 `HOST` 和 `PORT` 覆盖监听地址和端口。手动更新代码后重启服务。

2 GB 共享 Linux 主机建议使用 [systemd 部署方案](deploy/README.md)。运行 `bash deploy/install-service.sh` 时会自动识别项目所在路径，账号和网站版本均保存在项目内的 `data/`。服务启动后，用服务器上的一次性设置码在 `/manager` 创建管理员账号。登录后可查看状态、修改账号，或从 GitHub 的 `main` 分支直接拉取源码，构建成功后切换网站。普通 `npm start` 和 GitHub Pages 不开放管理面板。

## 本地开发

```sh
npm ci
npm run validate
npm run dev
```

已附生成的资源，直接预览无需安装 Blender。运行 `npm run build` 构建静态站点，`npm run preview` 预览 dist。

## GitHub Pages

首次部署时，在仓库的 **Settings → Pages → Build and deployment** 中将 **Source** 设为 **GitHub Actions**。推送到 `main` 或在 Actions 中手动运行 [Deploy to GitHub Pages](.github/workflows/pages.yml) 后，工作流会校验内容，按 Pages 的实际路径构建站点并发布 `dist/`。

## 使用

- 整车总览右侧直接选配。手机点「自由搭配」，切换车架、套件、车把与轮组。选择自动保存在当前浏览器，可点「恢复默认」。车架下管两侧的文字默认显示，可用「字标」关闭。
- 在「车架组」先选品牌，再选系列与型号。目录包含 20 个品牌的 84 款碟刹架和 3 款圈刹架。品牌按英文名排列，标注可选数量。换品牌时优先保留制动类型，自动装上该品牌首款匹配的车架。点车架或前叉也能在「这辆车上」切换。也可搜索「SL9」「梅花 Y1Rs」并点「换装车架」。默认车型仍是 Tarmac SL8。
- 在「车架组」选择 Factor ONE、OSTRO VAM、MONZA 或 O2 VAM。点车架下方的「搭配」可同时装上参考把组和轮组，单独切换车架会保留已有选择。也可以独立选择「车把 → 把组型号」和「轮组 → 轮组参考系列」。Black Inc 的「看对照」打开其他花鼓的教学剖面。
- 选择套件品牌与系列，变速方式随具体型号确定。105 R7100 的机械和 Di2 版本分列。制动选项同时取决于车架和手柄。在「车架组」选择带「圈刹」标识的 Ritchey Road Logic、Cannondale CAAD12 或 Specialized S-Works Tarmac SL5，会装上前后双轴夹器、拉线与快拆杆。原套件仅支持碟刹时，切至同品牌的圈刹套件。圈刹示例采用 700C、最大标称胎宽 30 mm。切回碟刹架会自动恢复碟刹。目录仍可单独对照未安装的制动结构。
- 在「套件 → 制动」切换液压碟刹与线拉碟刹。DURA-ACE、ULTEGRA、Rival 22 和 Chorus 可换装公路拉线手柄搭配 TRP Spyre。两种碟刹共用碟片，圈刹夹住轮圈。搜索「油压碟刹」或「线拉碟刹」可独立查看前后卡钳、拆解和制动动画。九套传动各 16 张参考图，另有 12 张线拉卡钳图，见[多角度建模依据](docs/REFERENCES.md#九套传动的建模图板)。
- 在「套件」查看 Shimano、SRAM 和 Campagnolo 的公路系列。搜索 R4000、Force AXS D2 或 CP Record 13 会定位到对应配置，保留整车选配。组件介绍中的原厂规格与手册会跟随配置切换。
- 左侧目录的「文档与白皮书」可按品牌、系列、类型及关键词查找官方资料。点「返回图鉴」或按 Esc 回到查阅前的视图。资料链接在新标签页打开，阅读时需要联网。
- 在「套件 → 功率计」切换盘爪式、曲柄贴片式与脚踏式，查看三个测量位置。在飞轮细节里点击齿片，查看大小盘对应的传动比。
- 码表按 Wahoo ELEMNT BOLT V2 建模，选中「码表座与码表」可查看斜面机头、LED 与按键布局。
- 车把可选一体把和分体把。选中油管或变速线，可透视管内路径。选择 Giant Propel Advanced SL 后，打开「车架组 → 一体式座管与顶部夹座」并拖动滑杆，查看夹座与车架的分离。
- 在轮组预设上调整轮径、框高、宽度、轮圈与轮胎类型、标称胎宽和辐条连接。点「查看轮圈与轮胎截面」比较有钩、无钩和管胎粘接床。切换轮组恢复该轮组的教学预设。700C 胎宽可选 23、25、28、30、32 mm，过窄的胎宽会联动调整轮圈。具体范围见[结构与术语核对](docs/REFERENCES.md#结构与术语核对)。
- 在整车上点击部件，它会跳出，其余部件变淡。有细节场景的部件（后拨、牙盘、花鼓等）单独跳出，其他部件连同所属部件组一起跳出。跳出时细节模型开始预载。再点一次或点旁边的「拆开」查看爆炸图，点空白处或按 Esc 逐级收回。鼠标左键旋转，右键平移，滚轮缩放。也可以点击播放或拖动爆炸滑杆，切换到大类后，滑杆控制该类内部的分离。桌面端可用画面右上角的按钮收起两侧面板，选择保存在当前浏览器。
- 点击部件、左侧目录、引线标签或搜索结果。按 `/` 聚焦搜索，方向键和回车浏览目录，按 Esc 收起。手机左上角打开目录，拖动或点按底部把手查看资料。
- 在「自由搭配 → 轮组 → 后花鼓」选择跟随轮组或单独指定花鼓。更换轮组恢复跟随，单独修改轮圈尺寸保留花鼓。点「看结构」查看当前选择。
- 在「套件 → 碟片」查看六种公路碟片：一体式、波浪边、两件式铆接、Campagnolo 钢辐、Shimano FREEZA 夹心散热和浮动式。拆开后用顶部下拉框切换，或在「搭配 → 套件 → 碟片」把其中一种装到整车上，默认跟随套件品牌。搜索 Paceline、FREEZA 或 Galfer 可直接打开对应结构。
- 在「套件 → 链条」拆开后，用顶部下拉框对照 Shimano DURA-ACE、ULTEGRA/105 与 SRAM RED、Force、PC-1130 链条的链板外形、销钉和快扣，默认显示当前套件对应的型号。搜索 Flattop、HYPERGLIDE+ 或 PowerLock 可直接打开。
- 在「轮组 → 花鼓」切换前后轮，点「查看装配」核对位置。后花鼓可以对照 Shimano DURA-ACE C36、DT Swiss EXP 与经典双簧、ENVE INNERDRIVE、Zipp 176D 与 ZR1、Onyx Vesper。切换细节只作比较，保留整车选配。也可以直接搜索品牌或型号。
- 滑行时可慢放一齿、连续播放或拖动相位。ZR1 在半齿距处切换接合爪组。Onyx 展示无齿超越。点 DT 的啮合角公式聚焦齿面，选择 18T 自动切到双簧。移动爆炸滑杆回到拆解模式。
- 默认跟随系统配色，可手动切换。减少动态效果模式直接定位，用户仍可主动播放机构演示。缺少 WebGL 2 时保留静态预览和中文目录。

## 生成和检查

三角面上限按单个模型计算，整车 120 万、普通细节 60 万、花鼓细节 80 万。整车在上限内保留原网格，压缩后仍检查 8 MB 的文件大小限制。详见[模型清单](docs/MODELS.md#三角面上限)。

完整重建资源时运行 `npm run models`，依次生成 GLB、PNG 并压缩模型。`npm run models:optimize` 也会从整车 PNG 生成透明的首屏 WebP。默认使用 macOS 的 `/Applications/Blender.app/Contents/MacOS/Blender`，可用 `BLENDER_BIN` 指定其他安装位置。

Vite 在构建或启动时将 `public/models/` 下的 GLB 原始字节数编入查看器，用于计算 gzip 等传输压缩下的下载进度。替换模型后请重新构建静态站点或重启服务，让大小清单与模型同步。

新增碟刹车架时，在 `blender/disc_profiles.py` 填写管型参数，在 `content/builds.json` 的 `frameset` 追加唯一 ID、品牌、型号、涂装与对应的 `study` 名称。以 SL9 为例，运行 `npm run models:build -- -- options/sl9` 后执行 `npm run models:optimize` 和 `npm run validate`。开发服务按选择加载对应 GLB，刷新页面可重新读取已缓存的选件。网页与本地 `bike.blend` 共用车架生成参数，网页使用统一装配位置和较低网格密度，手工修改工作文件不会自动同步到网页。

建模入口为 `blender/build_all.py`。脚本使用毫米绘制，输出以米为单位的 glTF，统一采用 Blender 3.6 的 NLA 轨道。整车资源承载 L1 和 L2，20 个细节入口按需加载。车架、传动、把组、碟片与 Black Inc 轮组的替换网格位于 `public/models/options`，不同套件对应的手柄、前拨、后拨、牙盘和飞轮细节位于 `public/models/variants`。相机空物体、节点 ID 和装配轴数据存放在 GLB 内。模型是教学示意，不应用作制造、装配或维修尺寸依据。

```sh
# 单独重建指定模型，省略参数时生成全套
npm run models:build -- -- detail/hub-dt-ratchet
npm run models:optimize
npm run validate
npm run build

# 检查车架开孔、把组接合、传动避让、前轮辐条转动、制动、碟片避让、手变与坐垫
bash scripts/blender.sh --gpu-backend opengl -b --factory-startup --python-exit-code 1 -P blender/check_assembly.py

# 独立检查 HTTP 服务、缓存、管理鉴权与本地 Git 更新（需要 Git）
npm run test:server

# 完整测试包含服务检查，初次运行且尚未安装 Playwright Firefox 时执行下一行
npx playwright install firefox
npm test
```

`npm run validate` 检查资料、GLB 节点与真实动画采样。测试使用隔离的无头 Firefox，自动开关本机临时 Vite 服务。截图、日志和报告保存在本地 `qa/` 目录，Git 忽略整个目录。按选件查找的实物图、规格与建模限制见 [装配参考](docs/REFERENCES.md)，各资源面数和动画见 [模型清单](docs/MODELS.md)，原图鉴资料见 [参考资料](content/SOURCES.md)，验收及后续事项见 [进度记录](docs/PROGRESS.md)。

## 圈刹车架对照

三款车架的照片与建模范围见[多角度参考](docs/REFERENCES.md#圈刹公路车架)。本地 `blender/roadbike-rim-brakes.blend` 分三个场景，第 1、49、97、145、193、241、289 帧依次查看整车、裸架、前夹器、后刹车桥、后勾爪、斜前视角和参考照片。单独生成网页模型可运行 `npm run models:build -- -- options/road-logic options/caad12 options/sl5`，再运行 `npm run models:optimize`。

## 数据与交付边界

- 六份内容文件使用嵌套子节点，细节文件由入口的 `detail` 指向。坐垫与锁踏的细节场景沿用整车中的相同部件 ID。
- 建模脚本和网页直接加载的 `public/models/`、`public/previews/` 随仓库分发。构建输出 `dist/` 不提交到 Git。
- `.blend` 工作文件只保存在本地，构建无需这些场景。`blender/roadbike-study.blend` 包含三辆可拆整车、前碟刹和 36T 端面棘轮，共五个场景。前三辆车拖动时间轴 0–60 帧可切换装配与拆解。
- 本地的 `blender/roadbike-groupsets.blend` 按套件设有 9 个场景。第 1、13、24 帧分别查看后拨外侧、内侧和拆解起点，第 97、193、289、385 帧切换手柄、前拨、牙盘和飞轮。有拉线手柄时第 481 帧查看拉线版。场景 10 对照液压碟刹、线拉碟刹与圈刹。每个场景最后一个相机标记对应参考图板，图号见[建模依据](docs/REFERENCES.md#九套传动的建模图板)。
- 本地的 `blender/factor.blend` 前四个场景可在 0–60 帧拆解整车，每辆车附侧面、正面和斜前相机。场景 05 和 06 分别对照轮组与把组。在新的 Blender 3.6 常规工程运行 [factor_study.py](blender/factor_study.py) 可重新生成。参考图和规格见 [Factor Road](docs/REFERENCES.md#factor-road-的参考搭配)。
- 本地的 `blender/roadbike-optimization-v3.blend` 保留 V2 装配过程。场景 00 以五个机位展示一体把根部与舵管夹座的融合、开孔与复装，每段 168 帧。第 1 帧是上版，第 150 帧是优化后。场景 01 按空格播放 13 段对照，场景 02 每 120 帧切换一张参考图板，场景 03–06 每 96 帧切换一款车架、把组、后拨或前轮，场景 07 在 0–60 帧拆解整车。照片只用于本地对照。
- 场景 08 展示 10 组边缘特写，09–11 分别对照整车与 17 个细节、34 个选件、40 个套件变体。每段 72 帧，前 36 帧显示 V2，后 36 帧显示 V3。文本编辑器中的「01 边缘检查 · 92 项.txt」列出起始帧。相机视角可用小键盘 0 切换。模型导出后，`npm run validate` 会解码全部 GLB 并逐面检查零面积三角形。
- 各选件按系列公开资料绘制，字标用系统字体排版，图片不作为网页贴图。车架共享轮轴、五通及车头定位，跨品牌混搭和自定义轮径用于结构对照，不能据此判断实车兼容性。Shimano R9270 的齿面运动以原理示意，HG L2 的 18 条花键属于飞轮接口。ENVE 波簧取自公开专利示例。单独选用的 DT 塔基仅改变花鼓细节。
