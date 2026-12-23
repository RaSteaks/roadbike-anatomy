<div align="center">

<img src="public/previews/bike.webp" alt="公路车解剖图鉴的整车渲染" width="760">

# 公路车解剖图鉴

**Road Bike Anatomy** · 一辆可以随意拆开的公路车

点一下，部件跳出来；再点一次，拆开看内部。从整车一直看到花鼓里的棘轮齿。

[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue)](LICENSE)
![Three.js](https://img.shields.io/badge/Three.js-0.183-black?logo=three.js)
![Blender](https://img.shields.io/badge/Blender-3.6-orange?logo=blender&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5.9-3178c6?logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-7-646cff?logo=vite&logoColor=white)

[在线体验](https://bike.rasteaks.com) · [快速开始](#快速开始) · [功能一览](#功能一览) · [操作速查](#操作速查) · [部署指南](deploy/README.md)

</div>

---

## 功能一览

| | 功能 | 说明 |
|---|---|---|
| 🔍 | **逐级拆解** | 整车 → 部件组 → 部件 → 内部细节。点击部件跳出，再点一次进入爆炸图；点空白处或左上角的「后退」逐级收回，拆开的部件先合拢，再放回车上。 |
| 🛠️ | **自由搭配** | 20 个品牌 96 款车架（84 款碟刹、12 款圈刹）、9 套套件、8 种把组、15 套轮组、6 种碟片，换装后整车实时更新，选择保存在浏览器里。 |
| ⚖️ | **套件对比** | 选一个部件和两种款式，并排查看 3D 结构和规格差别：牙盘组、飞轮、前后拨、手柄、圈刹夹器、快拆花鼓、锁踏和锁片。 |
| 🚴 | **传动实验室 · Cadence Lab** | 点选牙盘和飞轮，观察链条换挡。固定踏频看车速，固定车速看所需踏频。可试算自定义齿数与轮周，查看全挡矩阵。 |
| 🔧 | **Tips · 装车与保养** | 轮胎、选配、装车、保养、骑前、排故六类共 40 条。按框高选气嘴、换算胎压、看当前搭配所需的后拨容量，或逐项勾选骑前清单。 |
| 📖 | **名词解释** | 9 类 99 条，从「2×12 速」「齿比」到「无钩轮圈」「浮动角」；选择类条目附优劣对照和建议，涉及零件的名词可直接打开爆炸图。 |
| ⚙️ | **机构动画** | 花鼓棘轮与棘爪、液压与线拉碟刹、圈刹夹器、快拆手柄、后拨换挡、锁踏入锁，可慢放、拖动相位。 |
| 🗂️ | **部件档案** | 位置与作用、「这辆车上」装的型号，以及概览、原理、品牌与档次、选购保养、资料五节，顶部目录可直接跳转。 |
| 🪜 | **品牌与档次** | 手柄、前后拨、牙盘、中轴、飞轮、链条、卡钳、碟片、车架、轮组、花鼓、轮胎、锁踏共 14 种零件，按品牌列出由旗舰到入门各档差在哪，标出这辆车装的那一档，可切换表格对比、直接装上或 3D 对比。数值取自厂商官网。 |
| 📚 | **文档与白皮书** | 按品牌、系列、类型检索 Shimano、SRAM、Campagnolo 等厂商的官方手册与规格表。 |
| 🧭 | **新手友好** | 首次访问弹出简短的使用说明；整车标注可在六大系统与主要零件之间切换；整车总览按系统列出这辆车装的零件，点名字即可跳出。 |
| 🔎 | **快速查找** | 搜索结果按零件、型号与系列、名词、Tips、介绍里提到、文档分组。型号（如 RD-R8150）直接定位到档次行，也能搜症状（如「变速不准」）。 |
| 📱 | **随处可用** | 桌面与手机自适应、深浅色主题、减少动态效果模式；不支持 WebGL 2 时自动退回静态预览和目录。 |

> [!NOTE]
> 模型是教学示意，用于理解结构，不能作为制造、装配或维修的尺寸依据，也不能据此判断实车零件是否兼容。

## 快速开始

需要 **Node.js 22.12+**（22.x）和 **npm 10**。仓库已附带生成好的模型和预览图，预览网页无需安装 Blender。

### 直接启动网页服务

```sh
npm ci --omit=dev
npm start
```

打开 <http://127.0.0.1:9999/>。启动时 Vite 在内存中编译一次，模型和图片直接从 `public/` 读取，不使用 `dist/`。可用环境变量 `HOST`、`PORT` 修改监听地址和端口；更新代码后重启服务即可。


## 操作速查

| 操作 | 鼠标与键盘 | 触屏 |
|---|---|---|
| 让部件跳出 | 单击部件 | 轻点部件 |
| 拆开看爆炸图 | 再次单击，或点浮标上的「拆开」 | 再点一次 |
| 逐级收回 | 点空白处、左上角「后退」，或按 <kbd>Esc</kbd> | 点空白处或「后退」 |
| 旋转 / 平移 / 缩放 | 左键拖动 / 右键拖动 / 滚轮 | 单指拖动 / 双指拖动 / 双指捏合 |
| 搜索 | 按 <kbd>/</kbd>，可搜零件、型号、名词或症状 | 点右上角放大镜 |
| 切换整车标注 | 右上角标注按钮：系统 → 零件 → 关闭 | 同左 |
| 查看标注说明 | 将鼠标停在名称上，或用 <kbd>Tab</kbd> 聚焦 | 轻点名称查看部件档案 |
| 浏览目录 | 方向键与 <kbd>Enter</kbd> | 左上角菜单 |
| 试换挡 | 目录底部「传动实验室」或搜索「踏频」 | 同左，也可从飞轮详情进入 |
| 查看部件档案 | 右侧面板 | 从底部上拉 |
| 重看使用说明 | 右上角 <kbd>?</kbd> | 右上角 <kbd>?</kbd> |

底部的播放键和「爆炸程度」滑杆可以一键拆开整车；进入部件组后，滑杆控制组内部件的分离。桌面端可用右上角按钮收起两侧面板。

## 功能详解

<details>
<summary><b>整车搭配与车架</b></summary>

- 整车总览的「搭配」页可以选配，手机点「自由搭配」。可切换车架、套件、车把与轮组，点「恢复默认」还原。下管两侧的品牌字标可用「字标」开关。
- 在「车架组」先选品牌、再选系列与型号。品牌按英文名排列并标注款数，中文名（如「梅花」「银贝斯」）也能直接搜索。换品牌时优先保留制动类型，搜索「SL9」「梅花 Y1Rs」等可直接换装。默认车型是 Specialized Tarmac SL8。
- Factor ONE、OSTRO VAM、MONZA 和 O2 VAM 附带参考把组与轮组，点车架下方的「搭配」一并装上；单独切换车架会保留兼容的选件。
- 选择 Giant Propel Advanced SL 后，打开「一体式座管与顶部夹座」并拖动滑杆，查看夹座与车架的分离。
- 车把可选一体把或分体把。装着一体把时查看弯把或把立，档案会说明这是对照结构，并可一键换装。
- 码表按 Wahoo ELEMNT BOLT V2 建模，选中「码表座与码表」可看机头、LED 与按键布局。

</details>

<details>
<summary><b>圈刹整车与零件</b></summary>

1. 在「整车总览 → 搭配 → 车架组 → 圈刹整车」选择 11 个品牌的 12 套参考搭配。搜索「圈刹」也能列出全部圈刹车型，点型号单换车架。
2. 先选 Tarmac SL5，再换 SL6，查看中心固定与双柱直装的区别。在 Scott Foil RC 上选择「圈刹夹器 → 后轮」，镜头会转到五通下方。拆开夹器，观察支点、块座、刹车皮与两侧制动边，再点「夹合与回位」。
3. 在「圈刹拉线」里拆开内线、螺旋增强层、管帽和串联快放。在「前后快拆杆」或「花鼓」里观察开口勾爪、偏心手柄、空心轴、轴承和塔基。用「套件对比」并排查看夹器或快拆后花鼓。
4. 圈刹轮组有 Shimano RS500、DT Swiss PR 1400 DICUT OXiC 21、Campagnolo Zonda C17 和 Bora WTO 45。后两者采用 G3 编法。图鉴的圈刹示例只用 700C，标称胎宽上限为 30 mm。自定义尺寸与跨代搭配仅用于结构教学。

[365 张圈刹参考图](docs/RIM-REFERENCES.md) · [车型、夹器和轮组依据](docs/REFERENCES.md#圈刹公路车架)

</details>

<details>
<summary><b>套件、变速与制动</b></summary>

- 选择套件品牌与系列，变速方式随型号确定；105 R7100 的机械版和 Di2 版分开列出。「套件」档案按品牌列出从入门到旗舰的各档差别和官方配置表，可直接把某一档装到车上。
- 选中「电子变速组件」可看到 Di2 电池分别接到前拨和后拨的两根电线；选中油管或变速线可透视管内走线。
- 制动选项同时取决于车架和手柄。选择圈刹车架时自动匹配拉线手柄和圈刹轮组。切回碟刹架时恢复碟刹与相应轮组。
- 在「套件 → 制动」切换液压碟刹与线拉碟刹。DURA-ACE、ULTEGRA、Rival 22 和 Chorus 可换装公路拉线手柄搭配 TRP Spyre。搜索「油压碟刹」或「线拉碟刹」可单独查看前后卡钳、拆解和制动动画。
- 「套件 → 碟片」有六种结构：一体式、波浪边、两件式铆接、Campagnolo 钢辐、Shimano FREEZA 夹心散热和浮动式。拆开后用顶部下拉框切换，或在「这辆车上」把其中一种装到整车。搜索 Paceline、FREEZA 或 Galfer 可直接打开。
- 「套件 → 链条」拆开后，可对照 Shimano DURA-ACE、ULTEGRA/105 与 SRAM RED、Force、PC-1130 的链板、销钉和快扣。
- 「套件 → 功率计」切换盘爪式、曲柄贴片式与脚踏式。在飞轮细节里点击齿片，可查看大小盘对应的传动比。
- 搜索 R4000、Force AXS D2 或 CP Record 13 会定位到对应的官方配置表，不会改动整车选配。部件介绍中的原厂规格与手册随配置切换。

</details>

<details>
<summary><b>传动实验室 · Cadence Lab</b></summary>

- 从结构目录、牙盘与飞轮档案或「齿比」「踏频」词条进入。已选飞轮齿片会带进实验室。点「返回图鉴」或按 <kbd>Esc</kbd> 恢复原先的视图。
- 试试从 50 × 17 换到 50 × 19。固定 90 rpm，按估算轮周 2,130 mm 计算，车速从 33.83 降到 30.27 km/h。若要保持原车速，踏频需要升到 100.6 rpm。
- 点 3D 盘片、齿数键、图上的点或矩阵单元格换挡。选「后轮」再点「踩一圈」，可比较曲柄与后轮转数。小盘被挡住时，点「透视」淡化其他齿片。
- 「调整配置」可选九套预设，也可输入单盘或双盘、逐片飞轮齿数和实测轮周。试算不改变整车搭配。固定车速时，矩阵默认显示各挡所需踏频，也可按统一参考踏频对比车速。
- 详见[传动实验室说明](docs/CADENCE-LAB.md)。模型演示稳定传动关系，交叉链提示和动画均不能作为装车兼容性依据。

</details>

<details>
<summary><b>轮组与花鼓</b></summary>

- 在轮组预设上调整轮径、框高、内宽、轮圈与轮胎类型、标称胎宽和辐条连接。点「查看轮圈与轮胎截面」比较有钩、无钩和管胎粘接床。700C 胎宽可选 23–32 mm，过窄的胎宽会联动调整轮圈。
- 碟刹后花鼓可以跟随轮组，也可以单独指定。圈刹花鼓随快拆轮组切换。可对照 Shimano DURA-ACE C36、DT Swiss EXP 与经典双簧、ENVE INNERDRIVE、Zipp 176D 与 ZR1、Onyx Vesper，切换只作比较，不改整车选配。
- 滑行动画可慢放一齿、连续播放或拖动相位：ZR1 在半齿距处切换接合爪组，Onyx 展示无齿超越；点 DT 的啮合角公式可聚焦齿面。

</details>

<details>
<summary><b>锁踏与锁片</b></summary>

- 锁踏细节可在「公路三孔」与「Wahoo Speedplay」之间切换，查看踏面、轴承、卡扣弹簧与锁片，并播放入锁动画。
- 「套件对比」里可以并排比较三孔锁踏与 Speedplay，以及 SPD-SL、LOOK KÉO、Speedplay、SPD 四种锁片的孔位、入锁方式、浮动角和行走便利性。
- 名词解释的「锁踏与锁片怎么选」给出四种系统的优劣和选择建议。

</details>

<details>
<summary><b>Tips · 装车与保养</b></summary>

- 在结构目录底部打开 Tips，按场景筛选，或在顶部搜索「气嘴长度」「后拨总容量」「雨骑」直达条目。顶部和页内搜索都支持完整分类名，搜索「刹车无力」「摔车」时优先显示停骑判断。
- 从目录或搜索打开气嘴选长，默认采用前后轮中较大的框高，方便选共用备胎。点击轮圈档案里的「按轮圈框高选气嘴长度」，会采用正在查看的那一轮。换装失败时，预设框高和后拨容量随整车恢复，手动试算不受影响。
- 例如框高 45 mm、气筒预留 15 mm 时，法嘴目标总长为 60 mm。剖面图和速查表随预留量更新，列出的长度是[选购示例](content/SOURCES.md#tips-装车与保养)。实车请优先查轮组厂的配表，并试接随车气筒。
- 展开「胎壁标的最高胎压要打满吗？」可换算 bar 和 psi。在 Tips 内切换分类或通过顶部搜索跳到其他技巧时，试算值、展开的问题和骑前勾选都会保留。离开后重新进入 Tips 会开始新一次检查。

</details>

<details>
<summary><b>学习与查阅</b></summary>

- **套件对比**可从目录底部进入，或点档案和名词解释里的「3D 对比」。两个模型同步旋转、共用拆解滑杆，按可用空间并排或上下排列。切到「重叠」可用蓝色半透明模型对照轮廓。开关「零件名」会保留当前视角和缩放。
- 对比模型载入失败时，规格表仍可查阅。点「重试」可重新载入已选的两款型号。
- **名词解释**：目录底部进入，可搜索和按类筛选；也会出现在顶部搜索结果里。
- **文档与白皮书**：按品牌、系列、类型和关键词查找官方资料，链接在新标签页打开。点「返回图鉴」或按 <kbd>Esc</kbd> 回到之前的视图。
- 默认跟随系统配色，可手动切换；减少动态效果模式下直接定位，仍可主动播放机构演示。

</details>

## 项目结构

```text
roadbike-anatomy/
├── content/              # 部件内容（6 个系统）、选配数据 builds.json、各品牌系列表
├── src/
│   ├── main.ts           # 页面骨架与交互入口
│   ├── scene/            # Three.js 查看器、模型加载、并排对比与传动动画
│   ├── state/            # 选择状态、整车配置、导航规则
│   ├── content/          # 内容加载、Tips、名词解释、厂商文档索引
│   └── ui/               # 面板、搭配、对比、Tips、名词、文档、使用说明
├── blender/              # 程序化建模：build_all.py 入口，parts/ 整车零件，details/ 细节场景
├── public/
│   ├── models/           # bike.glb、detail/、variants/、options/
│   └── previews/         # 首屏图、细节静态图、选件缩略图
├── scripts/              # 服务、模型压缩、内容校验、测试
├── deploy/               # systemd 部署与管理面板
└── docs/                 # 建模参考、模型清单、进度记录
```

## 生成模型

建模入口是 [`blender/build_all.py`](blender/build_all.py)。脚本以毫米绘制，输出以米为单位的 glTF，统一使用 Blender 3.6 的 NLA 轨道。整车模型承载 L1–L2，22 个细节场景按需加载：

| 目录 | 内容 |
|---|---|
| `public/models/bike.glb` | 整车与全部可替换的整车级配置 |
| `public/models/detail/` | 默认配置的细节场景（L3） |
| `public/models/variants/` | 各套件的手柄、前后拨、牙盘、飞轮，圈刹传动、夹器、快拆花鼓，Speedplay 锁踏和四种锁片，以及实验室的共享传动零件 |
| `public/models/options/` | 车架、传动、把组、碟片与 Black Inc 或圈刹轮组的替换网格 |

```sh
npm run models                                        # 完整重建：生成 GLB 与 PNG，再压缩
npm run models:build -- -- detail/hub-dt-ratchet      # 只重建指定模型
npm run models:optimize -- detail/hub-dt-ratchet      # 只压缩指定模型，省略参数时检查全部
npm run validate
```


<details>
<summary><b>新增一款碟刹车架</b></summary>

1. 在 `blender/disc_profiles.py` 填写管型参数。
2. 在 `content/builds.json` 的 `frameset` 追加唯一 ID、品牌、型号、涂装和对应的 `study` 名称。
3. 在 `blender/parts/lettering.py` 的 `PRINT` 中按车型 ID 填写下管字标长度、字高（毫米）和中心位置（五通为 0，头管为 1）。新增品牌时，在 `TYPE` 中指定文字、系统字体、倾斜度和字距。
4. 以 SL9 为例：

   ```sh
   npm run models:build -- -- options/sl9
   npm run models:optimize -- options/sl9
   npm run validate
   ```

网页与本地 `bike.blend` 共用车架生成参数，但网页使用统一的装配位置和较低的网格密度，手工修改工作文件不会自动同步到网页。

</details>


<details>
<summary><b>本地 Blender 工作文件</b></summary>

`.blend` 工作文件只保存在本地，构建网页模型不需要它们。综合工程 `blender/bike.blend` 保留原有 275 个场景。圈刹系列的完整搭配、零件和参考图单独保存在 `blender/rim-series.blend`。在顶部场景选择器中搜索车名，或按「整车」「车体」「车架」「零件」「研究」筛选导入场景。文本编辑器中的「00 · 场景索引」列出了来源工程和原场景名。下表中的原工程名用于追溯来源。

相同的车架和零件共享网格数据，位置、涂装和动画仍按对象保留。编辑共享网格会同步影响所有使用它的对象。只修改某一辆车时，请先在对象数据属性中点击网格名称旁的用户数，生成独立副本。

| 文件 | 内容 |
|---|---|
| `blender/bike.blend` | 01–84 为原有车型，与网页共用车架生成参数；「Pedals & Cleats」用于 Speedplay 锁踏与四种锁片的建模；另含 11 个工程的 189 个场景 |
| `blender/roadbike-study.blend` | 三辆可拆整车、前碟刹和 36T 端面棘轮，共五个场景；前三辆车在 0–60 帧切换装配与拆解 |
| `blender/roadbike-groupsets.blend` | 每套套件一个场景（共 9 个），第 1、13、24 帧看后拨外侧、内侧和拆解起点，第 97、193、289、385 帧切换手柄、前拨、牙盘和飞轮，第 481 帧看拉线版；场景 10 对照三种制动 |
| `blender/rim-series.blend` | 34 个独立圈刹场景。整车 1–289 帧每 24 帧切换视角，313–373 帧拆解。夹器和快拆 1–60 帧演示动作，97–157 帧拆解。图像编辑器搜索 `RIM` 加三位图号。 |
| `blender/roadbike-rim-brakes.blend` | 早期三款圈刹车架，第 1、49、97、145、193、241、289 帧依次看整车、裸架、前夹器、后刹车桥、后勾爪、斜前视角和参考照片 |
| `blender/factor.blend` | 四辆 Factor 整车（0–60 帧拆解）及轮组、把组对照；可用 [factor_study.py](blender/factor_study.py) 重新生成 |
| `blender/roadbike-optimization-v3.blend` | 一体把与舵管夹座的优化过程、13 段前后对照、参考图板、边缘特写与 92 项边缘检查清单 |

圈刹研究工程使用 [rim_study.py](blender/rim_study.py) 生成。运行下列命令可重建 34 个场景，最后一条可选，输出 274 个多角度视图。参考照片仅在本地保留，打包时若有 `qa/rim-series/references.json` 和相应的 `refs/` 原图，会一并嵌入工程。没有照片也可生成全部模型。

```sh
bash scripts/blender.sh --gpu-backend opengl -b --factory-startup --python-exit-code 1 -P blender/rim_study.py -- build
bash scripts/blender.sh --gpu-backend opengl -b --factory-startup --python-exit-code 1 -P blender/rim_study.py -- pack
bash scripts/blender.sh --gpu-backend opengl -b --factory-startup --python-exit-code 1 -P blender/rim_study.py -- render
```

在本地 `bike.blend` 搜索「零件 · 套件」。九套配置的三维模型与静态对照图共用时间轴。离车后拨展示弹簧回位姿态，装车时按链条长度定位。

| 帧 | 查看内容 |
|---|---|
| 1 / 13 / 193 / 289 | 后拨外侧、后拨内侧、前拨、牙盘与曲柄 |
| 24 / 216 / 312 | 后拨、前拨、牙盘开始拆解 |
| 600 / 605 / 610 / 615 / 620 | 相机背景中的实物与模型同角度对照，依次为后拨、前拨、牙盘、右曲柄和左曲柄 |
| 625 起每 24 帧 | [原始参考图](docs/REFERENCES.md#前后拨牙盘与曲柄原图)，也可在图像编辑器中搜索 `HD` |

对照页位于 `qa/fit-study/proof/index.html`，提供修改前后两版、滑动叠图和补充角度。两版使用同一组拟合相机参数。照片只提供相对深度，不能据此获取实物毫米尺寸。工作文件、实物图和对照页只保存在本地。可用下列命令复查拆解行程与内嵌图片。

```sh
bash scripts/blender.sh --gpu-backend opengl -b --factory-startup blender/bike.blend --python-exit-code 1 -P blender/drivetrain_study.py -- verify
```

参考图板与图号见[建模依据](docs/REFERENCES.md#九套传动的建模图板)，圈刹车架见[多角度参考](docs/REFERENCES.md#圈刹公路车架)，Factor 搭配见 [Factor Road](docs/REFERENCES.md#factor-road-的参考搭配)。

</details>


## 相关文档

| 文档 | 内容 |
|---|---|
| [装配参考](docs/REFERENCES.md) | 按选件查找的实物图、规格与建模限制 |
| [模型清单](docs/MODELS.md) | 各模型的面数、大小与动画 |
| [Cadence Lab · 公路车传动实验室](docs/CADENCE-LAB.md) | 换挡实验、挡位矩阵、3D 传动动画与模型重建 |
| [参考资料](content/SOURCES.md) | 图鉴内容的资料来源 |
| [进度记录](docs/PROGRESS.md) | 验收记录与后续事项 |
| [部署指南](deploy/README.md) | systemd 服务、管理面板与更新流程 |

## 技术栈

[Three.js](https://threejs.org/) · [GSAP](https://gsap.com/) · [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh) · [glTF Transform](https://gltf-transform.dev/) · [meshoptimizer](https://github.com/zeux/meshoptimizer) · [Vite](https://vite.dev/) · [TypeScript](https://www.typescriptlang.org/) · [Blender 3.6](https://www.blender.org/) · [Playwright](https://playwright.dev/)

## 许可证

[GNU Affero General Public License v3.0](LICENSE)。
