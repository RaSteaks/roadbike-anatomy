# 选件实物图与装配依据

## 多角度核对

| 组件 | 参考视图 | 建模与检查范围 |
| --- | --- | --- |
| 握套与刹把 | [ST-R9270 外侧](https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICShiftBrakeLever/cg4SHICShiftBrakeLeverRoadUrbanHydraulicDiscBrake/ST-R9270-R-shic219-primary_1.jpg) · [内侧](https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICShiftBrakeLever/cg4SHICShiftBrakeLeverRoadUrbanHydraulicDiscBrake/ST-R9270-R-shic219-primary_2.jpg) · [Shimano 规格](https://bike.shimano.com/en-NZ/products/components/pdp.P-ST-R9270-R.html) | 侧视核对掌托下凹、握峰和刹把回弯，斜视核对变速拨片与握套裙边。各品牌保留各自的握峰和按键，共用弯把安装点。 |
| 车把与把立 | [AB02 产品图库](https://blackinc.cc/products/integrated-aero-barstem-ab02) · [Factor 设计说明](https://factorbikes.com/products/black-inc-integrated-aero-barstem) | 俯视对照 40 mm 翼面与 3° 后掠，正视对照两侧合计 30 mm 外撇。检查握套接触把带，刹把和拨片在静止位置避开把带。 |
| 轮圈与外胎 | [303 S 轮圈与气嘴](https://www.cyclingweekly.com/news/product-news/what-are-hookless-rims-and-do-you-need-them-468466) · [GP 5000 胎侧与胎肩](https://www.cyclingweekly.com/news/product-news/new-continental-grand-prix-5000-tan-wall-transparent-version-launches-489035) | 胎侧、胎肩和胎唇分段建模。气嘴保留在六点方向，辐条孔沿轮圈错开半个孔距。五辐轮以相邻叶片之间的间隙容纳气嘴。 |
| 坐垫 | [Power 底面](https://www.biker-boarder.de/specialized/2335427_pa.html) · [Mirror 分层与开口](https://www.specialized.com/gb/en/romin-evo-pro-with-mirror/p/1000148714) | 对照开孔边缘的包覆、后部导轨支座和底壳。坐垫是多种结构的组合示意，内部晶格按剖面生成。 |
| 锁踏与锁片 | [PD-R9100](https://ride.shimano.com/products/pd-r9100) · [SM-SH11](https://ride.shimano.com/products/sm-sh11) · [功率计轴芯](https://cigalacycling.de/products/right-pedal-with-sensor-for-assioma-duo) | 俯视与底视分别核对承托面和三孔滑动垫片，侧视核对后扣、轴肩和传感器。不同品牌的传感器仅用于位置对照。 |

### 装配优化的补充视角

| 部位 | 参考资料 | 核对内容 |
| --- | --- | --- |
| 头碗与把立 | [SL8 手册第 10 页，PDF 第 12 页](https://rideandco.com/wp-content/uploads/2024/06/2024_TARMAC_SL8_USER_MANUAL_FRENCH.pdf#page=12) · [AB02 图库](https://blackinc.cc/products/integrated-aero-barstem-ab02) | 分体面盖与一体把的装配顺序、单个预压顶盖、分体垫圈。背视核对夹缝及两颗反向螺栓，底视核对舵管孔及码表架连接面。 |
| 前花鼓与制动 | [Zipp 303 S 花鼓分解图](https://www.sram.com/globalassets/document-hierarchy/spare-parts/spare-parts-catalog-archive/2021-zipp-spare-parts-catalog.pdf#page=12) · [Shimano BR-R9270](https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-BR-R9270-4807.pdf) | 核对碟侧法兰、中心锁紧接口、夹器桥及转接座。法兰横向位置根据教学网格的旋转避让设定。 |
| 后拨与尾钩 | [Shimano RD-R8150](https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-RD-R8150-4864A.pdf) · [S5 传动侧与斜上方装车照](https://www.cyclist.co.uk/in-depth/pro-bike-visma-lease-a-bike-unreleased-cervelo-s5-2025) | 区分车架尾钩和后拨连接臂，核对螺栓位置、右后下叉与盘片之间的空间。 |
| 车架与轮胎 | [REACTO 实拍](https://granfondo-cycling.com/merida-reacto-team-2026-review/) · [Aeroad CFR 分解图](https://www.canyon.com/on/demandware.static/-/Library-Sites-canyon-shared/default/dw4afbb967/explosiondrawings/2024/aeroad/R108-01_BOM_Aeroad%20CFR.pdf) | 结合侧视、斜前、后轮上方及轴端视角检查下管走向、立管切口、轮胎空间和后勾爪。 |

模型的轮轴、五通与手变安装点为统一教学基准。装配脚本在车轴、五通及把立夹孔周缘取样，检查头管通道、前胎与下管、各车架与各套件的静态避让，并每 2° 采样前轮辐条在一个重复区间内与夹器的接触。以上检查只覆盖脚本列出的装配状态。照片无法确定公差、内部壁厚或完整运动间隙。

## 车架组

模型以五通和前后轮轴为基准对齐实物侧视图，分别调整上下管走向、头管前缘、立管轮廓、后上叉接点、叉腿曲线与座管。页面用排版文字来标识品牌。下表只链接实物来源，缩略图来自本项目 Blender 模型。

| 参考系列 | 观察重点 | 图片来源 | 本地建模 |
| --- | --- | --- | --- |
| Specialized Tarmac SL8 | 闪电 · 前伸头管与纤细座管 | [产品页](https://www.thecyclingfix.com.au/products/2025-specialized-tarmac-sl8-frameset-gloss-white) · [侧视图](https://www.thecyclingfix.com.au/cdn/shop/files/2025-Specialized-Tarmac-SL8-Frameset-Gloss-White.png?v=1749111964&width=1024) | ![Tarmac SL8](../public/previews/options/sl8.png) |
| Pinarello DOGMA F | 皮娜瑞罗 · 波形前叉与非对称后叉 | [产品页](https://mariposabicycles.ca/products/dogma-f-frameset-2025) · [侧视图](https://mariposabicycles.ca/cdn/shop/files/Website-hero-P25_DOGMA_F_G110_SRAM-RED_PRINCETON_ORE3.jpg?v=1759956929) | ![DOGMA F](../public/previews/options/dogma.png) |
| Canyon Aeroad CFR | 高截面下管与低位后上叉 | [产品页](https://marktplatz.bike/Canyon-Aeroad%20CFR%20Tensor%20%7C%20Modelljahr%202025) · [侧视图](https://marktplatz.bike/static/images/Modelle/Canyon/2025/Fahrrad/Aeroad-CFR-Tensor/side_001_bike-detail-1x.png) | ![Aeroad CFR](../public/previews/options/aeroad.png) |
| Giant TCR Advanced Pro | 捷安特 · 大斜度上管与紧凑后三角 | [产品页](https://giant-store.jp/onomichi/bike/6142/) · [侧视图](https://images2.giant-bicycles.com/b_white%2Cc_pad%2Ch_2000%2Cq_80/pvm9uja1wqsonwwi0xox/MY25-TCR-Advanced-Pro-FF_Color-D-Rainstorm.jpg) | ![TCR Advanced Pro](../public/previews/options/tcr.png) |
| Giant Propel Advanced SL | 一体式座管、顶部夹座与内走线 | [Giant 车架规格](https://www.giant-bicycles.com/gb/propel-advanced-sl-frameset-2025) · [Propel 手册](https://static.giant-bicycles.com/Manuals/Bikes/Giant/Propel/Giant_Propel_EN.pdf) | ![Propel Advanced SL](../public/previews/options/propel.png) |
| Trek Madone SLR Gen 8 | 崔克 · 立管上方留有贯通开口 | [产品页](https://99spokes.com/bikes/trek/2025/madone-slr-gen-8-frameset) · [侧视图](https://d2yn9m4p3q9iyv.cloudfront.net/trek/2025/madone-slr-gen-8-frameset/thumbs/1000/91948.webp) | ![Madone SLR Gen 8](../public/previews/options/madone.png) |
| Cervélo S5 | 宽扁头管与贴合后轮的立管 | [产品页](https://thebikebroker.nl/de/products/cervelo-s5-frameset-kleur-lithium-white-wit) · [侧视图](https://thebikebroker.nl/cdn/shop/files/cervelo-s5-frame-wit.jpg?v=1756875757&width=1600) | ![S5](../public/previews/options/s5.png) |
| Colnago V4Rs | 梅花 · 平缓上管与收窄后上叉 | [产品页](https://andoscycleworks.com/products/colnago-v4rs-road-disc-frameset-rvbu) · [侧视图](https://andoscycleworks.com/cdn/shop/files/Colnago_V4Rs_24_-_viola-laterale__78803.jpg?v=1714620333) | ![V4Rs](../public/previews/options/v4rs.png) |
| Merida REACTO | 美利达 · 加深座管与后轮切口 | [产品页](https://shop.merida.jp/products/2027-reacto-10k-fream-set-ec-limited) · [侧视图](https://shop.merida.jp/cdn/shop/files/REACTO_10K_FRM_MPS_EC_EKX2.jpg?v=1779426475&width=1680) | ![REACTO](../public/previews/options/reacto.png) |
| Orbea Orca OMX | 纤细管型与高位后上叉 | [产品页](https://imaginarybikeworks.com/products/orbea-orca-omx-frameset) · [侧视图](https://imaginarybikeworks.com/cdn/shop/files/Orca-OMX-Frameset-green.jpg?v=1772473575&width=3840) | ![Orca OMX](../public/previews/options/orca.png) |
| CUBE Litening Aero | 扁平上管与宽肩前叉 | [产品页](https://99spokes.com/en/bikes/cube/2025/litening-aero-c68x-frameset?nxtPmakerId=cube&nxtPmodelId=litening-aero-c68x-frameset&nxtPyear=2025) · [侧视图](https://d2yn9m4p3q9iyv.cloudfront.net/cube/2025/litening-aero-c68x-frameset/thumbs/1000/92f10.webp) | ![Litening Aero](../public/previews/options/litening.png) |
| Factor ONE | 窄前缘、上扬翼面、宽跨拱形叉冠 | [产品页](https://factorbikes.com/bikes/one) · [正面](https://images.ctfassets.net/uyc32o2uod42/26K7kPxCgOR2yG4KeN60zz/2f3479690ae42691b5315224d03baee4/ONE%C3%A2__new-PDP_Feature-Card-ONE-02-BAR_ADJUSTABILITY.jpg) · [斜前](https://images.ctfassets.net/uyc32o2uod42/2C7NaZdKxt4D5Um8VQEPPS/dd5239eed49a254e37f7b5528e842b73/ONE%C3%A2__new-PDP_Feature-Card-ONE-01-COCKPIT_REDEFINED.jpg) · [把高](https://images.ctfassets.net/uyc32o2uod42/AKFFw6gryKXmxVebCAn1V/493d7cce052f0b24dd6cd2219c70aa2e/ONE%C3%A2__new-PDP_Feature-ONE-Barstems.jpg) · [后三角](https://images.ctfassets.net/uyc32o2uod42/w3otGgssxJf98I8J4PaCj/f5189907270ddddb04d32c01c4327831/ONE%C3%A2__new-PDP_Feature-Card-ONE-03-AERO-OPTIMISED_TYRE_CLEARANCE.jpg) | ![ONE](../public/previews/options/factor-one.png) |
| Factor OSTRO VAM | 两端渐宽的头管、薄翼形座杆 | [产品页](https://factorbikes.com/bikes/ostro-vam) · [头管正面](https://images.ctfassets.net/uyc32o2uod42/3s12xQULLyVZ6M5Xodhz16/8e0c534d7dab01f304376d36ad49570c/Jay_02Ostro_VAM_headtube_hompeage.png) · [驱动侧斜前](https://images.ctfassets.net/uyc32o2uod42/2iGcUr30jiQ7u0ttpR8Kyq/d3fd8220513e7c8633cce06b06dc6057/Studio-OSTRO_VAM-Icon-Blue-Ultegra-4858Silver-ds45.png) · [非驱动侧](https://images.ctfassets.net/uyc32o2uod42/2iYGglBnydpDf1VuZ9oGdE/fd70b2d58e94f9e399bb8ed74ffc4618/pdp-hero-OSTRO-VAM-v2-White-Chrome-nds45.png) · [座杆夹](https://images.ctfassets.net/uyc32o2uod42/68Dm6ziLhyw8dnorRrx9mI/aee8b70467a52c94bb82eccbc8bf54ef/ostro_2024_chrome_detail_002-4716x2358-40ddb90.jpg) | ![OSTRO VAM](../public/previews/options/ostro-vam.png) |
| Factor MONZA | 收腰头管、下管储物舱与双夹座 | [产品页](https://factorbikes.com/bikes/monza) · [斜前](https://images.ctfassets.net/uyc32o2uod42/2FoXMD6ovQQi5nv9HZK7c3/d3cb14cdb19312d5b42986d74517f0d9/Feature-Card-MONZA-05.jpg) · [叉冠局部](https://images.ctfassets.net/uyc32o2uod42/3tYhMLaYmvlILsXO8S7nsM/d8f6e32a7c860c2025c2b4f88be2ae15/Feature-Card-MONZA-02.jpg) · [储物舱](https://images.ctfassets.net/uyc32o2uod42/4mXAbtwrzV5P3juN1gvpaz/29d43f854facf96e1e3e8b7f97a6a366/Feature-Card-MONZA-03.jpg) · [座管](https://images.ctfassets.net/uyc32o2uod42/7KRHHdeM8rssw0NWmayN9f/16a80d5c2048c198b8daa13c75a4d87d/Feature-Card-MONZA-06.jpg) | ![MONZA](../public/previews/options/monza.png) |
| Factor O2 VAM | 超薄上管、外置座杆与纤细叉腿 | [产品页](https://factorbikes.com/bikes/o2-vam) · [正面](https://images.ctfassets.net/uyc32o2uod42/3lcfwwWJ42hZTS6eLtbPgW/d8e8d340078f8fd54c7f4d057bcaab31/Benefits-O2-VAM-Orca_Blue_03.jpg) · [斜前](https://images.ctfassets.net/uyc32o2uod42/7nZta9dUaNEuYRAZOCAg0y/e42fbe26fd85af679e225e854b0a5371/Studio-O2-VAM-Orca-Blue-Ultegra-2833ilver-ds45.png) · [头管侧面](https://images.ctfassets.net/uyc32o2uod42/3ES8ONc2VrdSqHJldG9PDP/1ffb1b76898e8c66e1d1b40bdc139bfb/Benefits-O2-VAM-Orca_Blue_02.jpg) · [外置座杆](https://images.ctfassets.net/uyc32o2uod42/5gRTHwe7J3iB3F96OtwT2i/6f70605e6b0da7695ca0b045c0a4df73/Benefits-O2-VAM-Orca_Blue_01.jpg) | ![O2 VAM](../public/previews/options/o2-vam.png) |

### 圈刹公路车架

| 圈刹款 | 多角度参考 | 建模特征 |
| --- | --- | --- |
| Ritchey Road Logic Signature Edition | [官方图库及规格](https://ritcheylogic.com/bike/frames/road-logic-frameset) · [正侧](https://cdn.sanity.io/images/pbcwwn3b/production/47d4edea55ad9f05cd4002708e7be4d254f51ce8-1180x640.jpg) · [头管与桥座](https://cdn.sanity.io/images/pbcwwn3b/production/e23441d32ed7b10664653d6b2352f4e833438fa8-1180x640.jpg) · [勾爪](https://cdn.sanity.io/images/pbcwwn3b/production/ecfb5a6a2cf7c92265d37f2d32a87949b8a1072b-1180x640.jpg) | 细圆钢管、接近水平的上管、头管两端扩径、上管止线座和裸露后刹线。 |
| Cannondale CAAD12 | [Elevate Cycling 58 cm 圈刹版图库](https://elevatecycling.com/products/58cm-cannondale-caad12-alloy-rim-brake-road-frameset-caad-17) | 两侧及前斜视图核对铝架的下管截面、扁上管、细后上叉和白色直叉。座管夹、上管进线口与后端按局部照绘制。 |
| Specialized S-Works Tarmac SL5 | [Elevate Cycling 54 cm 圈刹版图库](https://elevatecycling.com/products/54cm-specialized-s-works-tarmac-sl5-carbon-rim-brake-frameset-26) | 由左右侧、斜前、五通与后叉近照确定上管弧线、加宽的头管连接、上管后出线口、座杆楔块及粗壮的后下叉。 |

圈刹架使用开口勾爪及独立快拆杆，叉冠和后刹车桥保留贯通的中心孔。三款后夹器按桥座位置分别建模，刹车皮与轮圈刹车边随轮宽联动。车架更换仍沿用图鉴的轮轴、花鼓端面间距、五通、尾钩孔位和把位，未复刻原车各尺码的全部尺寸。轮组对照沿用现有轮圈并示意刹车边，700C 和 30 mm 是本图鉴圈刹示例的选配范围，不能作为实车适配结论。字标采用系统字体排版。

### Factor Road 的参考搭配

[Road 目录](https://factorbikes.com/bikes/road-bikes)中的四款车架共享图鉴的轮轴、五通和手变安装点。依据正面、侧面和斜视图分别拟合头管收腰、叉肩拱顶和叉腿的横向位置。ONE 单独绘制前置转向件和上扬的把翼，MONZA 表示储物舱盖轮廓。照片透视、未公开截面、车架尺码和走线结构都会影响实际尺寸。文字采用系统字体排版。

| 车架 | 把组 | 轮组 | 前 / 后框高 (mm) | 内宽 (mm) | 前 / 后辐数 |
| --- | --- | --- | --- | --- | --- |
| ONE | [ONE Integrated Barstem](https://factorbikes.com/products/one-integrated-barstem) | [SIXTY TWO](https://blackinc.cc/products/62-sixty-two-carbon-aero-wheelset) | 62 / 62 | 23 | 20 / 20 |
| OSTRO VAM | [Black Inc AB02](https://factorbikes.com/products/black-inc-integrated-aero-barstem) | [48\|58](https://factorbikes.com/products/black-inc-48-58-wheelset) | 48 / 58 | 23 | 20 / 20 |
| MONZA | [Black Inc HB04](https://factorbikes.com/products/black-inc-integrated-barstem-hb04) | [FORTY FIVE](https://factorbikes.com/bikes/monza) | 45 / 45 | 21 | 24 / 24 |
| O2 VAM | [Black Inc Integrated](https://factorbikes.com/bikes/o2-vam) | [28\|33](https://factorbikes.com/products/black-inc-28-33-wheelset) | 28 / 33 | 23 | 24 / 24 |

[轮组目录](https://factorbikes.com/black-inc-wheels)另有 [FIVE](https://factorbikes.com/products/black-inc-five-wheelset)，前后均为 30 mm 框高、21 mm 内宽的五辐整体轮。图鉴将碳辐与轮圈分开高亮以便观察。[ONE 的 HYPER 62 搭配](https://factorbikes.com/news/one-plus-hyper-62-the-ultimate-alliance)可单独选择，[前 16 后 20 辐](https://blackinc.cc/products/hyper-62)，内宽 23 mm。整车呈现对应鼓壳，花鼓内部机构另用 Zipp 176D 对照，齿数和结构仅描述对照模型。手动更换后花鼓时，普通辐条轮的后轮跟随所选花鼓的教学编法。

[公路配件](https://factorbikes.com/parts-accessories)还包括带延伸把和臂托的 [AB03](https://factorbikes.com/products/black-inc-integrated-aero-barstem-with-extensions)，以及 [Carbon Road Handlebar](https://factorbikes.com/products/black-inc-carbon-road-handlebar) 与 [Road Stem](https://factorbikes.com/products/road-stem) 组成的分体把。ONE 把组为该车专用。通用安装点允许在网页上进行跨车架对照，不能据此判断实车兼容性。

[SL8 车架页](https://www.specialized.com/us/en/tarmac-sl8-frameset-fact-10r-carbon/p/4221541)与 [DOGMA F 车架页](https://pinarello.com/usa/en/bikes/road/competition/new-dogma-f/dogma-f)补充了定位和前叉依据。因图鉴采用统一的装配基准，几何表展示的是教学车架尺寸。涂装、字形、前叉孔位和混搭组合不对应某一台原厂成车。

## 套件与牙盘

[SRAM Road](https://www.sram.com/en/sram/road) 展示 RED、Force 和 Rival AXS。图鉴还保留 [Force AXS D2](https://www.sram.com/en/sram/road/series/force-axs-d2) 和 [Rival 22](https://www.sram.com/en/sram/road/series/sram-rival)。RED E1 组件使用 [Road AXS 手册](https://docs.sram.com/zh-CN/publications/6TmfV97fHWv8kvGXVegoTy/UM%20-%20Road%20AXS%20and%20XPLR%20AXS)，Force D2 的变速组件使用 [eTap AXS 手册](https://docs.sram.com/zh-CN/publications/2bJvdvYz3DCAfCZVNeUucG/UM%20-%20eTap%20AXS)。SRAM 把 Apex 与 XPLR 放在 Gravel 目录。

[Campagnolo 公路目录](https://www.campagnolo.com/us-en/road/groupsets-for-racing-bicycles/) 分列 Record 13 与 Super Record 13 的公路双盘、All Road 双盘及公路单盘。图鉴的 `record` 选件对应 [Super Record Wireless 12s 配置表](https://media.campagnolo.com/seecommerce/original/C-CL-SUPER-RECORD-S-WRL-DB-12S-GC1)。Chorus 12s 的 [液压碟刹](https://www.campagnolo.com/us-en/chorus-disc-brake/) 和 [圈刹](https://www.campagnolo.com/us-en/chorus-rim-brake/) 版本都用机械变速。

「文档与白皮书」和组件页共用 [资料索引](../src/content/references.ts)。白皮书收录 [Specialized Tarmac SL8](https://specialized.a.bigcontent.io/v1/static/ROAD-5793-White-Paper-2023-Tarmac-SL8) 与 [Zipp Total System Efficiency](https://www.sram.com/globalassets/publicsites/cms-campaign-pages-not-story-pages/zipp/totalsystemeffeciency/pdf-downloads/tse-explained2.pdf)。用户手册、技术手册、兼容表及配置表单独分类。

[Shimano ROAD 系列表](https://productinfo.shimano.com/en/lineup)按系列、代次和变速配置整理在 [公路套件数据](../content/shimano-road.json) 中。该表列出厂商推荐组合，实车互换性需另查兼容表。R9200、R8100 另列计时赛和铁三版本，跨系列的弯把液压碟刹 1×12 Di2 单独展示。TIAGRA R4000 为 2×11，4700 有 2×10 和 3×10。SORA、CLARIS 的代号取自表内手柄与拨链器型号。

组件介绍使用 [Shimano 中文技术文件](https://si.shimano.com/zh-CN/)。例如 105 R7100 的 [机械前拨](https://si.shimano.com/zh-CN/dm/RAFD012) 和 [Di2 前拨](https://si.shimano.com/zh-CN/dm/RAFD011) 各有手册，后者与 [DURA-ACE、ULTEGRA Di2 前拨](https://si.shimano.com/zh-CN/dm/RAFD010) 也有区别。手柄规格按左右侧链接。图鉴中的四套 Shimano 传动均可查阅 [12 速飞轮手册](https://si.shimano.com/zh-CN/dm/RACS010)。

选项中的品牌是厂商，系列是厂商旗下产品线。105 的两种变速版本共用 FC-R7100 牙盘。表中的齿比为本图鉴选用的示例。中轴、链线、紧固件和碳布纹理经过简化。各品牌内未取得单独实拍角度的零件沿用同系列的结构特征。

| 品牌 | 系列和牙盘实物参考 | 大小盘 | 飞轮资料 |
| --- | --- | --- | --- |
| Shimano | [Dura-Ace Di2 · FC-R9200](https://bike.shimano.com/en-UK/products/components/pdp.P-FC-R9200.html) | 50/34T | [11–30T 拆件图](https://si.shimano.com/en/pdfs/ev/CS-R9200-4808/EV-CS-R9200-4808A.pdf) |
| Shimano | [Ultegra Di2 · FC-R8100](https://bike.shimano.com/en-UK/products/components/pdp.P-FC-R8100.html) | 52/36T | [11–34T 拆件图](https://si.shimano.com/de/pdfs/ev/CS-R8100-4861/EV-CS-R8100-4861A.pdf) |
| Shimano | [105 Di2 / 105 机械 · FC-R7100](https://bike.shimano.com/en-UK/products/components/pdp.P-FC-R7100.html) | 50/34T | [11–34T 片序](https://bike.shimano.com/en-UK/products/components/pdp.P-CS-R7101-12.html) |
| SRAM | [RED AXS](https://www.sram.com/en/sram/models/fc-red-e1) | 48/35T | [XG-1290](https://www.sram.com/en/sram/models/cs-xg-1290-e1) |
| SRAM | [Force AXS](https://www.sram.com/en/sram/models/fc-frc-d2) | 46/33T | [XG-1270](https://www.sram.com/en/sram/models/CS-XG-1270-E1) |
| SRAM | [Rival 22](https://www.sram.com/en/sram/models/fc-riv-2x11-a1) | 50/34T | [11 速兼容表](https://www.sram.com/globalassets/document-hierarchy/compatibility-map/road/compatibility-map-road-2018.pdf#page=2) |
| Campagnolo | [Super Record Wireless](https://www.campagnolo.com/us-en/super-record-wireless-crankset/CFCSUPERRECORDWRLDB12S.html) | 45/29T | [12 速无线系统片序](https://www.campagnolo.com/on/demandware.static/-/Library-Sites-campagnoloLibrary/default/dwa20518bd/pdf/User_manual_%2012s_WL_Sprockets_Campagnolo_Rev01_02_23.pdf) |
| Campagnolo | [Chorus](https://www.campagnolo.com/us-en/chorus-crankset-12x2-speed/CFCCHORUS12S.html) | 48/32T | [12 速片序](https://www.campagnolo.com/on/demandware.static/-/Library-Sites-campagnoloLibrary/default/dwa4db678d/pdf/035_2414_Technical_manual_sprockets_12s_Campagnolo_Rev01_04_19_FRA.pdf#page=4) |

独立牙盘参考还有 [ROTOR ALDHU / INspider](https://rotorbike.com/en-us/inspider-aldhu-shimano-2x12-crankset.html) 与 [FSA K-Force Team Edition](https://shop.fullspeedahead.com/series/k-force/powermeters/road/powerbox-k-force-team-edition)。两者列入主流品牌资料，网页套件选择仍随上表切换原配牙盘。

## 前拨、后拨与手柄

### DURA-ACE RD-R9250

[驱动侧实物图](https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICRearDerailleur/cg4SHICRearDerailleurDi2spec/RD-R9250-shic219-primary_1.jpg)与[装车近景](https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICRearDerailleur/cg4SHICRearDerailleurDi2spec/RD-R9250-shic219-primary_4.jpg)用于对照短转接连杆、电机壳、外连杆和导轮架轮廓。上导轮从驱动侧看会被壳体遮挡，转到内侧可以同时观察两轮。[规格表](https://productinfo.shimano.com/en/product/RD-R9250)列出 11T 导轮和 37T 总容量。[零件分解图](https://si.shimano.com/en/pdfs/ev/RD-R9250-4812/EV-RD-R9250-4812.pdf)第 8–13 项可对照张紧弹簧、密封圈、内外板、导轮组和固定螺丝。

本模型采用尾钩安装。尾钩留在车架上，后拨固定轴与下方螺纹孔同轴。装配检查验证该孔位、装车静态避让以及换挡示意中的三个挡位和两个过渡位置。壳体截面和弹簧尺寸按外观拟合，未模拟完整的弹簧受力或动态链条啮合。

### 其他组件与系列对照

- Shimano 参考 [FD-R9250](https://bike.shimano.com/products/components/pdp.P-FD-R9250.html)、[机械前拨结构](https://bike.shimano.com/products/components/pdp.P-FD-R7000-F.html)、[RD-R9250 装车照](https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICRearDerailleur/cg4SHICRearDerailleurDi2spec/RD-R9250-shic219-primary_4.jpg)、[后拨分解图](https://si.shimano.com/en/pdfs/ev/RD-R9250-4812/EV-RD-R9250-4812.pdf)与 [Ultegra 后拨](https://bike.shimano.com/en-UK/products/components/pdp.P-RD-R8150.html)。
- SRAM 参考 [RED 前拨](https://www.sram.com/en/sram/models/fd-red-e-e1)、[Rival 前拨](https://www.sram.com/en/service/models/fd-riv-b1)和 [SRAM 2025 零件目录](https://www.sram.com/globalassets/document-hierarchy/spare-parts/spare-parts-catalog-archive/2025-sram-spare-parts-catalog.pdf#page=6)。第 6、10、23、28 页用于对照导轮、电池与手柄内部。
- Campagnolo 参考 [Super Record Wireless 前拨](https://www.campagnolo.com/us-en/super-record-wireless-front-derailleur/CFDSUPERRECORDWRLDB12S.html)、[Chorus 前拨](https://www.campagnolo.com/ch-en/chorus-front-derailleur/CFDCHORUS12S.html)、[无线后拨](https://media.campagnolo.com/seecommerce/original/C-RD-SUPER-RECORD-WRL-DB-12S-TM2EN)与 [Chorus 后拨](https://media.campagnolo.com/seecommerce/original/C-RD-CHORUS-12S-TM1EN)。
- 仓库附有[后拨拆解预览](../public/previews/rear-derailleur.png)和[前拨拆解预览](../public/previews/front-derailleur.png)。换挡演示使用三片相邻飞轮，展示链条位置与连杆位移的关系。

## 制动、轮圈与花鼓

- 前 160 mm 平装转换座、后 140 mm 直装依据 [Shimano 平装接口手册](https://si.shimano.com/en/pdfs/dm/RADBR01/DM-RADBR01-11-ENG.pdf#page=41)和 [SRAM 安装图](https://www.sram.com/globalassets/document-hierarchy/frame-fit-specifications/aftermarket/disc-brake-caliper-mounting-specifications-for-road-and-mtb.pdf#page=8)。圈刹参考 [BR-R7000 爆炸图](https://si.shimano.com/en/pdfs/ev/BR-R7000-4325/EV-BR-R7000-4325.pdf)和 [双枢轴夹器手册](https://si.shimano.com/en/pdfs/dm/RACBR01/DM-RACBR01-03-ENG.pdf#page=25)。圈刹夹器单独展示。制动动画使用固定尺寸的局部示意件。
- 轮圈参考 [Zipp 303 S](https://www.sram.com/en/service/models/wh-303-stld-a1)、[ENVE SES 2.3](https://enve.com/products/ses-2-3)、[Shimano C36](https://bike.shimano.com/products/components/pdp.P-WH-R9270-C36-TL-R.html)、[Roval Rapide CLX II](https://www.specialized.com/ca/fr/roval-rapide-clx-ii/p/205440)、[DT Swiss ARC 1100](https://www.dtswiss.com/en/support/product-support?matnr=WARC110AIDXCA12557) 与 [轮径说明](https://www.dtswiss.com/en/support/wheel-characteristics/rim-diameter-road)。轮组预设提供框高、内宽和对应的后花鼓结构。用户改动后的尺寸仅作结构对照。

### 后花鼓参考

| 轮组选项或单独对照 | 传动结构与建模依据 |
| --- | --- |
| Shimano DURA-ACE C36 | [WH-R9270-C36-TL-R 零件表](https://si.shimano.com/en/pdfs/ev/WH-R9270-C36-TL-R-4827/EV-WH-R9270-C36-TL-R-4827B.pdf)列出左 15 颗、右 13 颗滚珠，以及右 16、左 8 根辐条。[经销商手册](https://si.shimano.com/en/pdfs/dm/RAWH010/DM-RAWH010-04-ENG.pdf#page=34)区分了滑环、弹簧和螺旋弹簧。[DIRECT ENGAGEMENT](https://bike.shimano.com/en-UK/technologies/details/direct-engagement.html) 使用端面啮合。[HG L2 的 18 条有效花键](https://bike.shimano.com/en-UK/stories/article/a-guide-to-shimanos-12-speed-freehubs-and-compatibility.html)是飞轮接口规格。内部总成的齿数与行程只用于演示，页面不推算原厂啮合角。 |
| DT Swiss ARC 1100 DICUT DB、Roval Rapide CLX II | [ARC 1100](https://www.dtswiss.com/en/wheels/wheels-road/aero/arc-1100-dicut-db) 与 [Rapide CLX II](https://www.specialized.com/us/en/roval-rapide-clx-ii/p/205440?color=329922-205440) 的参考版本共用 180 Ratchet EXP 36T 原理图。Roval 使用自己的鼓壳。对照 [EXP 单直簧](https://www.dtswiss.com/en/wheels/wheels-technology/ratchet-exp-technology)、[经典双锥簧](https://www.dtswiss.com/en/wheels/ratchet-overview)及[啮合角](https://www.dtswiss.com/en/wheels/wheels-technology/engagement-angle-technology)。18T 只展示经典结构，双簧行程按等刚度平分。 |
| ENVE SES 2.3 | 采用配备 [INNERDRIVE 的版本](https://support.enve.com/hc/en-us/articles/13610173108251-SES-2-3-Gen4-Spoke-Chart)。[标准版](https://enve.com/pages/innerdrive-hubs)棘轮直径 42 mm，公路标配 60T。对照 40T、80T 和 100T。内花键截面和鼓壳侧波簧采用[专利 US20240181807A1 图 11](https://patents.google.com/patent/US20240181807A1/en)所示方案，不推断所有量产代次均使用同样部件。 |
| Zipp 303 S、ZR1 对照 | [303 S 零件资料](https://www.sram.com/en/service/models/wh-303-stld-a1)列出 76D / 176D。[Zipp 花鼓技术](https://www.sram.com/en/zipp/campaigns/zipp-hub-technology)给出 176 的三爪 36 点和 ZR1 的两组三爪 66 点。以等距内齿表达半齿距错相，每组在一圈内落座 33 次。 |
| Onyx Vesper 对照 | [Onyx 楔块离合器](https://onyxrp.com/tech/)依靠异形楔块在光滑内外滚道间锁紧。模型展示轻触和锁紧两种状态，楔块数量、轮廓与摆角仅作示意。 |

补充对照包括 [Shimano ULTEGRA R8170](https://bike.shimano.com/products/components/pdp.P-WH-R8170-C36-TL-R.html)、[Mavic ID360](https://www.mavic.com/en-int/t/systems-accessories-road-more-control-less-effort)、[Campagnolo N3W 与棘爪规格](https://media.campagnolo.com/seecommerce/original/W-WR-BORA-ULTRA-WTO-45-C23-DB-CT2EN#page=3)、[Chris King RingDrive](https://chrisking.com/pages/technology)、[Hope Pro 5](https://www.hopetech.com/news/the-all-new-pro-5-hub/)、[Industry Nine Hydra](https://industrynine.com/documents/catalogUSA.pdf#page=4) 和 [Project321 G3](https://project321.com/pages/g3-hub-technology)。

整车按预设切换后鼓壳、辐条座与塔基。C36 和 Rapide 后轮以 16∶8 展示支撑角差异，Black Inc 采用各款的辐数，其他后轮共用对称编排。前轮、法兰细节、花键轮廓与交叉编法经过简化。176D 与 ZR1、经典 DT 与 EXP 分别共用同系列的整车外形，在细节视图切换机构。跨品牌组合用于比较，不代表可直接互换。

### 碟片参考

建模前按结构查了正面、背面与斜侧实物图：Galfer 官方产品图提供一体式波浪碟（DB102W）、Center Lock 版（DB102WCL）和浮动碟（DB112FLWCL）的正面，[SRAM 碟片总览](https://www.sram.com/en/service/articles/SRAM-Brake-Rotor-Overview)提供六钉与 Paceline X 的正面及多片叠放的斜侧图，用来核对钢片厚度、倒圆边和铆钉头高度。Shimano RT-MT900 的正面与斜面取自 [bike-components 商品页](https://www.bike-components.com/en-eu/p/rt-mt900-center-lock-brake-rotor-for-xtr-dura-ace-w-internal-teeth-62092)，Campagnolo 03 的正面取自 [Canyon 商品页](https://www.canyon.com/en-ca/gear/bike-parts/brakes/disc-brakes/campagnolo-03-afs%2Fcenterlock-brake-rotor/9101252.html)。Wikimedia Commons 的 [Shimano RT99](https://commons.wikimedia.org/wiki/File:Shimano_RT99_Disc_Rotors_for_Road.jpg)、[Ultegra 装车照](https://commons.wikimedia.org/wiki/File:Shimano_Ultegra_bicycle_disc_brake_(2015)_-_02.jpg) 与 [六钉碟片配 Torx 工具](https://commons.wikimedia.org/wiki/File:Bicycle_disc_brake_rotor_with_Torx_screwdriver_set.jpg) 用于核对鳍片立体形状、卡钳包夹位置和螺栓头。

| 分类 | 模型 | 依据与简化 |
| --- | --- | --- |
| 一体式 · 六钉 | SRAM CenterLine 一体式 | 整片不锈钢，六根弯辐、斜向长孔、44 mm 孔距和 T25 螺栓。外形参照 SRAM 六钉碟片，弯辐和孔数为示意。 |
| 一体式 · 波浪边 | Galfer Wave DB102W | [Galfer 碟片目录](https://galfer.com/bike/products/brake-discs/)中的 160 mm 六钉公路款。16 瓣外缘，双排长孔错开半个节距。 |
| 两件式 · 铆接 | SRAM Paceline X | 七臂黑色铝盘爪、七颗铆钉、圆边钢环与双排斜孔。SRAM 标注厚度 1.85 mm，仅 Center Lock。 |
| 两件式 · 钢辐 | Campagnolo 03 DB-160C3 | 六根弯曲钢辐连到紧凑铝芯，六颗铆钉；零售页说明为 AFS/Center Lock 两件式、倒圆外缘。 |
| 三层夹心 · 鳍片 | Shimano RT-MT900 FREEZA | [FREEZA 技术说明](https://bike.shimano.com/en-NA/technologies/details/ice-technologies-freeza.html)：不锈钢、铝、不锈钢三层，铝层延伸为散热鳍片。五臂盘爪与五颗铆钉照实物，鳍片轮廓简化。 |
| 浮动式 | Galfer DB112FLWCL | 五个浮动销，销身穿过钢环与盘爪对合的圆孔并留间隙，另加波形垫圈。[Hope 浮动碟](https://www.hopetech.com/products/brakes/discs/floating-6-bolt-rotor/)同为铝中心加不锈钢摩擦面，厚 1.8 mm。 |

所有碟片的摩擦面都在 ±0.925 mm 内，与卡钳来令片的模型行程一致。六钉碟片在整车上经 Center Lock 转接座安装；Center Lock 碟片使用花鼓自带的锁环。分类、尺寸和接口说明见 `content/groupset.json` 的碟片条目。

### 链条参考

链条细节按型号区分结构，不按套件单独出文件。SRAM 官方产品页提供 [RED CN-RED-E1](https://www.sram.com/en/sram/models/cn-red-e1) 的侧视图（Flattop 外板顶边平直、两销之间的减重窗、中空销、PowerLock D1 快扣）和 [PC-1130](https://www.sram.com/en/sram/models/cn-1130-a1) 的斜视图；[Force CN-FRC-D1](https://www.sram.com/en/sram/models/cn-frc-d1) 标注为实心销。Shimano 的 [CN-M9100](https://bike.shimano.com/products/components/pdp.P-CN-M9100.html) 规格列出中空销和加长的内板，[CN-M8100](https://bike.shimano.com/en-NA/products/components/pdp.P-CN-M8100.html) 为实心销；[SM-CN910-12 快扣](https://www.canyon.com/en-pt/gear/bike-parts/drivetrain/chains/shimano-sm-cn910-12-speed-quick-link-chain-connector/10008280.html)取自零售页正反两片的斜视图。Wikimedia Commons 的 [CN-HG901](https://commons.wikimedia.org/wiki/File:Shimano_CN-HG901.jpg)、[Dura-Ace/XTR 链条](https://commons.wikimedia.org/wiki/File:Dura_ace_(XTR)_%C5%82a%C5%84cuch.jpg)和 [SRAM Power Link](https://commons.wikimedia.org/wiki/File:SRAM_Power_Link.jpg) 用于核对销孔凸环、链板收腰和快扣槽形。

| 模型 | 对应套件 | 建模差异 |
| --- | --- | --- |
| Shimano DURA-ACE CN-M9100 | DURA-ACE | HYPERGLIDE+ 内板下缘加长，外板销孔凸环，中空销，SM-CN910-12 快扣。 |
| Shimano CN-M8100 / CN-M7100 | ULTEGRA、105 | 链板与 M9100 相同，实心铆销。两者的表面处理差异未建模。 |
| SRAM RED CN-RED-E1 | RED | Flattop：内外板顶边平直、外宽略窄；中空销；内外板减重窗；Flattop PowerLock。 |
| SRAM Force CN-FRC-D1 | Force | Flattop 外形，实心销，无减重窗。 |
| SRAM PC-1130 | Rival 22 | 11 速传统 8 字形链板，外宽略宽，实心销，11 速 PowerLock。 |
| 通用示意 | Campagnolo | 保留原来的通用滚子链结构，未按 Campagnolo 原厂链板与接头建模。 |

链宽、板厚和槽形为示意值，只反映相对差异，不能当作兼容性依据。

### 码表与车架字标

码表按 Wahoo ELEMNT BOLT V2 建模。尺寸 77.5 × 47.2 × 21.3 mm 取自 [Wahoo 产品信息](https://support.wahoofitness.com/hc/en-us/articles/22186449789842)。按键与 LED 布局参照 [BikeRadar](https://www.bikeradar.com/reviews/training/gps-computers/cycle-computers/wahoo-elemnt-bolt-v2-review)、[Cycling Weekly](https://www.cyclingweekly.com/reviews/computers-and-heart-rate-monitors/wahoo-elemnt-bolt-v2-bike-computer-long-term-review) 和 [OutdoorGearLab](https://outdoorgearlab.com/reviews/biking/bike-computer/wahoo-fitness-elemnt-bolt-v2) 的正面、侧面、背面与装车照片：屏下三颗凸起按键，左侧电源键，右侧两颗翻页键，顶部一排 7 颗 LED，背面四分之一圈卡座，后端 USB-C。斜面机头与 wahoo 字样另参考 Wikimedia Commons 的 [BOLT 正面](https://commons.wikimedia.org/wiki/File:Wahoo_Elemnt_Bolt_Front.jpg)与[背面](https://commons.wikimedia.org/wiki/File:Wahoo_Elemnt_Bolt_Back.jpg)。屏幕内容和按键纹理未建模。

车架字标改用更接近各品牌字形风格的系统字体：Cervélo 与 Orbea 用圆体小写，Canyon 与 Factor 用 DIN，Merida 用 DIN 窄体，Trek 用 Impact。这些只是替代字体，并非厂商的原版字标。字形曲线采样从 5 提到 7。网格只沿横跨管身的方向细分，因此字标与管面的间隙小于 0.12 mm。整车网页模型不再简化字标网格：原先简化后的长三角形会切入弯曲管面，使字母下缘被遮挡。

## 结构与术语核对

### 套件与手柄

下表列出各代套件的手柄版本。圈刹车架只列出有拉线圈刹手柄的套件，碟刹车架使用液压碟刹版。未安装的制动结构可单独对照。

| 套件 | 变速 | 液压碟刹手柄 | 拉线圈刹手柄 |
| --- | --- | --- | --- |
| Shimano DURA-ACE R9200 | Di2 | [ST-R9270](https://bike.shimano.com/en-NZ/products/components/pdp.P-ST-R9270-R.html) | [ST-R9250，有线 Di2](https://bike.shimano.com/en-NA/products/components/pdp.P-ST-R9250-R.html) |
| Shimano ULTEGRA R8100 | Di2 | [ST-R8171](https://bike.shimano.com/products/components/pdp.P-ST-R8171-R.html) | [ST-R8150，有线 Di2](https://bike.shimano.com/en-NA/products/components/pdp.P-ST-R8150-R.html) |
| Shimano 105 R7100 | Di2 或机械，分别选型 | [ST-R7170](https://bike.shimano.com/en-NA/products/components/pdp.P-ST-R7170-R.html) / [ST-R7120](https://bike.shimano.com/products/components/pdp.P-ST-R7120-L.html) | — |
| SRAM RED AXS E1 / Force AXS D2 | 电子 | [AXS HRD](https://support.sram.com/hc/en-us/articles/6226002912923-Are-there-12-speed-rim-brake-options) | 本图不含早期 eTap AXS 圈刹版本 |
| SRAM Rival 22 | 机械 | [Rival 22 HRD](https://www.sram.com/globalassets/document-hierarchy/spare-parts/spare-parts-catalog/2026-sram-spare-parts-catalog.pdf#page=22) | [Rival 22 DoubleTap](https://www.sram.com/globalassets/document-hierarchy/compatibility-map/road/compatibility-map-road-2018.pdf#page=2) |
| Campagnolo Super Record Wireless 12s | 电子 | [Ergopower Wireless DB](https://media.campagnolo.com/seecommerce/original/C-CL-SUPER-RECORD-DB-12S-TM6EN#page=3) | — |
| Campagnolo Chorus 12s | 机械 | [Ergopower DB](https://media.campagnolo.com/seecommerce/original/C-CL-CHORUS-12S-TM6EN#page=13) | [Ergopower 拉线版](https://media.campagnolo.com/seecommerce/original/C-CL-CHORUS-12S-TM6EN#page=13) |

### 安装位置和命名

- **盘爪、曲柄、脚踏**分别对应 spider、crank arm、pedal。[SIGEYI AXO](https://www.sigeyishop.com/products-axo/) 测量盘爪处的扭矩。[SIGEYI 适配说明](https://www.sigeyishop.com/faq/)指出 Shimano 公路曲柄的盘爪与右臂连成一体。切换盘爪式时，模型借用选中牙盘的爪臂布局说明测量位置。曲柄贴片与脚踏轴心分别参考 [4iiii PRECISION](https://4iiii.com/products/precision-non-drive-ride-ready/) 和 [Garmin Rally](https://support.garmin.com/en-MY/?faq=HMHFxLoZnQ0FQM7isA3608)。功率关系式为 P = τ × ω，τ 是扭矩，ω 是角速度。
- **车架立管、座管、坐弓夹具**分别对应 seat tube、seatpost、saddle clamp。[Giant 车主手册](https://static.giant-bicycles.com/Manuals/English_1737390187.pdf#page=4)用于核对车架管名。Propel Advanced SL 采用 ISP，模型将延伸段并入车架，只拆顶部夹座。TCR Advanced Pro 保留插入式座管。选配共用示意管路，装配时仅显示接头附近的短线段。
- **双控手柄、曲柄组、筒轴、辐条帽**参照 Shimano 中文[弯把零件](https://bike.shimano.com/zh-CN/stories/article/shimano-cues-for-drop-bar.html)、[筒轴轮组](https://bike.shimano.com/zh-CN/products/components/pdp.P-WH-MT601-TL-R12-275.html)与[辐条系统](https://bike.shimano.com/zh-CN/technologies/details/optbal.html)。常用别称可搜索。锁鞋的双旋钮、鞋面和后跟支撑参考 [Shimano RC903](https://bike.shimano.com/en-NA/products/apparel/pdp.P-SH-RC903.html)。

### 轮圈、轮胎和辐条

- [Schwalbe 轮胎类型](https://www.schwalbe.com/en/technology-faq/tire-types/)区分传统管胎、配内胎的开口胎和真空胎。图鉴用「开口胎」表示配独立内胎的普通外胎。管胎配专用粘接床，无钩圈只展示适配的真空胎。[Schwalbe 配合表](https://www.schwalbe.com/media/f5/9b/3e/1716878352/Reifen_Felgenkombination_ETRTO_EN_%282%29.pdf)说明无钩圈即便使用内胎也要选兼容胎款。[Continental 说明](https://www.continental-tires.com/us/en/tire-knowledge/hookless-vs-hooked-rims/)要求同时遵守轮圈与轮胎限制。
- 教学选项中，19、20、21、23、25 mm 内宽对应的最小示例胎宽依次为 23、23、25、28、30 mm，无钩示例从 25 mm 起。选择较窄轮胎时优先保留胎宽并联动调整轮圈，选择较宽轮圈时优先保留内宽。该范围仅用于图形对照，不能据此判断特定产品可装、实际外宽、胎压或车架间隙。管胎截面独立使用弧形胎床。
- [ENVE](https://support.enve.com/hc/en-us/articles/360039854351-Spoke-Chart-and-Tension) 和 [DT Swiss ARC 1100 DB 80](https://www.dtswiss.com/en/support/product-support?matnr=WARC110AIDXCA12557) 示例采用内藏帽。无独立帽的粘接式示例参考 [Lightweight OBERMAYER EVO](https://lightweight.info/en/wheels/obermayerevo)。三种方案沿用相同的教学编法，区别在轮圈端。
