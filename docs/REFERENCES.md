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

[逐张查阅实物图和零件图](RIM-REFERENCES.md)。图板共 365 张，含 343 张实拍或产品图及 22 页分解图与规格表。整车按车型核对侧面轮廓，再用前后斜面、叉冠、后桥、五通、快拆和手变近景确定部件相互位置。公开图库中的相关推荐不作为建模来源。表中轮组与套件为可换装的教学示例，可能与车队原装年份及配置不同。

| 车型与拍摄来源 | 图号 | 夹器安装 | 造型依据 | 图鉴搭配 |
| --- | --- | --- | --- | --- |
| [Ritchey Road Logic Signature](https://ritcheylogic.com/bike/frames/road-logic-frameset) | 001–009 | 叉冠与后桥单孔 | 经典红钢架 · 圆管、高位后上叉与外走线 | Chorus Ergopower · Zonda C17 |
| [Cannondale CAAD12](https://www.s-rinten.com/road/cannondale/2017_cannondale_caad12_105_vol/) | 010–028 | 叉冠与后桥单孔 | 珍珠白铝架 · 扁上管、纤细后上叉与外置座管夹 | Rival 22 DoubleTap · WH-RS500-TL |
| [Specialized S-Works Tarmac SL5](https://www.cyclingnews.com/news/bob-jungels-specialized-s-works-tarmac-gallery/) | 029–079 | 叉冠与后桥单孔 | 炭黑碳架 · 弧形上管、宽五通与内藏座杆楔块 | ST-R8150 · PR 1400 DICUT OXiC 21 |
| [Pinarello DOGMA F10](https://www.cyclingnews.com/features/chris-froomes-pinarello-dogma-f10-pro-bike-gallery/) | 080–101 | 叉冠与后桥单孔 | 凹面下管、波形叉腿和勾爪尾翼 | ST-R9250 · Bora WTO 45 |
| [Canyon Ultimate CF SLX](https://www.cyclingnews.com/features/jesus-herradas-canyon-ultimate-cf-slx-8-0-gallery/) | 102–139 | 叉冠与后桥单孔 | 细上管、立管内藏夹座与后刹出线孔 | Chorus Ergopower · Bora WTO 45 |
| [Giant TCR Advanced SL](https://www.cyclingnews.com/features/tom-dumoulins-giant-tcr-advanced-sl-0-gallery/) | 140–158 | 叉冠与后桥单孔 | 紧凑后三角、斜上管和一体式座管 | ST-R9250 · PR 1400 DICUT OXiC 21 |
| [Bianchi Specialissima CV](https://www.cyclingnews.com/features/robert-gesinks-tour-de-france-bianchi-specialissima/) | 159–177 | 叉冠与后桥单孔 | 浅青碳架、纤细高位后上叉与细腰头管 | Chorus Ergopower · Zonda C17 |
| [Specialized S-Works Tarmac SL6](https://www.cyclingnews.com/features/peter-sagans-s-works-tarmac-sl6-gallery/) | 178–198 | 叉肩与后上叉双柱 | 下沉式后上叉、短座管夹座与宽叉肩 | ST-R9250 · Bora WTO 45 |
| [Trek Émonda SLR](https://www.cyclingnews.com/features/laurent-didiers-trek-emonda-slr-race-shop-limited-gallery/) | 199–223 | 叉肩与后上叉双柱 | 外套式座杆、上管顶出线与直装座 | ST-R8150 · PR 1400 DICUT OXiC 21 |
| [Colnago C64](https://www.flickr.com/photos/glorycycles/albums/72157715566852448/) | 224–233 | 叉肩与后上叉双柱 | 碳纤维套管接头、粉色叉肩与一体座管接头 | Chorus Ergopower · Bora WTO 45 |
| [BMC Teammachine SLR01](https://www.cyclingnews.com/features/richie-portes-bmc-teammachine-slr01-gallery-2/) | 234–257 | 叉肩与后上叉双柱 | 棱面下管、低位后上叉与隐藏座杆锁块 | ST-R8150 · WH-RS500-TL |
| [Scott Foil RC](https://www.cyclingnews.com/features/damien-howsons-scott-foil-rc-gallery/) | 258–279 | 叉肩双柱、五通下置 | 截尾翼形立管、下沉后叉与五通下置刹车 | ST-R9250 · Bora WTO 45 |

车架与前叉使用向下开放的勾爪，花鼓开档为前 100、后 130 mm。与原来的 142 mm 后端基准相比，后勾爪、塔基、飞轮、尾钩与后拨的横向位置各向内收 6 mm，链条按实装齿片重新走线。两种制动接口用各自的座孔、螺栓与支点。Ritchey 上管保留一段外露钢索，常规内走线车架在上管两端露出外管，Foil RC 的后线经下管引到五通。统一轮轴、五通、把位、胎座直径及系统字体字标，不能据此推断原车尺码、公差或实车适配。

#### 夹器与线管

- Shimano 的中心安装、双柱直装及五通下置机构根据[双枢轴夹器经销商手册](https://si.shimano.com/en/pdfs/dm/RACBR10/DM-RACBR10-01-ENG.pdf)核对。前后夹器的实际零件并不完全相同。网页用同一系列的局部夹臂表示前后结构，分别定位安装面。五通下置示例单独画出 [BR-RS811-R](https://bike.shimano.com/en-NA/products/components/pdp.P-BR-RS811-R.html) 与 [SM-CB90](https://bike.shimano.com/en-NA/products/components/pdp.P-SM-CB90.html) 式线管快放，图鉴仅提供两套 Shimano 拉线手柄与之搭配。
- [Rival 22](https://www.sram.com/en/sram/models/rb-riv-b1)、[S-900](https://www.sram.com/en/sram/models/rb-s-900-a1)、[Chorus](https://www.campagnolo.com/us-en/chorus-brakes/CBRCHORUS12S.html) 和 [Campagnolo Direct Mount](https://www.campagnolo.com/gb-en/direct-mount-campagnolo-brake/CBRRECORD12SDM.html) 用于核对偏置枢轴、夹臂开孔、调节筒和夹线位置。Campagnolo 的释放销在手柄上。夹合动画使用固定外宽 28 mm 的弧段，按左右刹车皮各自首次接触的位置求转角。运动示意不模拟刹车皮压缩和热变形。
- [Jagwire 线管](https://www.jagwire.com/en/article/40-244/road-pro-brake-kit)、[Kool Stop 块座](https://koolstop.com/products/advanced-road-holder-dura2-threaded) 与 [SwissStop 胶块](https://swissstop.ch/brakepads/rimbrakes/flashpro/blackprince/) 用来区分线芯、外管、压接件、滑轨和摩擦块。拉线剖面采用常见的螺旋增强层示意。胶块配色只帮助区分图中的摩擦材料，实车应查看厂商配对说明。

#### 圈刹轮组与快拆

| 参考轮组 | 前 / 后框高 | 内宽 / 外宽 | 前 / 后辐数 | 可观察的结构 |
| --- | --- | --- | --- | --- |
| Shimano RS500-TL [前轮](https://productinfo.shimano.com/en/product/WH-RS500-TL-F) · [后轮](https://productinfo.shimano.com/en/product/WH-RS500-TL-R) | 24 / 24 mm | 15 / 20.8 mm | 16 / 20 | 浅色铝制动边、杯锥与快拆。 |
| DT Swiss PR 1400 DICUT OXiC 21 [前轮](https://www.dtswiss.com/en/support/product-support?matnr=WPR1400AAQXS104087) · [后轮](https://www.dtswiss.com/en/support/product-support?matnr=WPR1400HRQJKA10993) | 21 / 21 mm | 18 / 21.5 mm | 20 / 24 | 深色涂层、独立轴承、双簧 36 SL 端齿环。 |
| [Campagnolo Zonda C17](https://www.campagnolo.com/us-en/zonda/WWRZONDA.html) | 24–27 / 27–30 mm | 17 / 23 mm | 16 / 21 | 轮圈内缘铣削，后轮七组三辐。下拉框列每侧最大框高，默认开口胎配内胎。 |
| [Campagnolo Bora WTO 45](https://www.campagnolo.com/us-en/bora-wto-45/WWRBORAWTODL45.html) | 45 / 45 mm | 19 / 26.5 mm | 18 / 21 | AC3 制动边纹理、USB 杯锥、G3 编法。 |

G3 后轮的传动侧与非传动侧分别为 14、7 根辐条。快拆杆、锥形弹簧与偏心手柄参考 [Ritchey Comp](https://ritcheylogic.com/bike/wheels/quick-release-skewer) 和 [RS500 后轮分解图](https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-WH-RS500-TL-R-4281B.pdf)。支承、密封、塔基与棘爪的局部图为原理示意，尤其是只提供塔基总成图的型号。轮圈制动边和刹车皮随内宽联动。图中允许在 700C 和最大标称胎宽 30 mm 范围内改变尺寸，调整后的组合不代表厂家在售规格。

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

选项中的品牌是厂商，系列是厂商旗下产品线。105 的两种变速版本共用 FC-R7100 牙盘。表中的齿比为本图鉴选用的示例。中轴、链线、紧固件和碳布纹理经过简化。逐套的实物图和拆件状态见[九套传动的建模图板](#九套传动的建模图板)。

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

- 前 160 mm 平装转换座、后 140 mm 直装依据 [Shimano 平装接口手册](https://si.shimano.com/en/pdfs/dm/RADBR01/DM-RADBR01-11-ENG.pdf#page=41)和 [SRAM 安装图](https://www.sram.com/globalassets/document-hierarchy/frame-fit-specifications/aftermarket/disc-brake-caliper-mounting-specifications-for-road-and-mtb.pdf#page=8)。圈刹参考 [BR-R7000 爆炸图](https://si.shimano.com/en/pdfs/ev/BR-R7000-4325/EV-BR-R7000-4325.pdf)和 [双枢轴夹器手册](https://si.shimano.com/en/pdfs/dm/RACBR01/DM-RACBR01-03-ENG.pdf#page=25)。圈刹夹器在圈刹车架上展示装配，在其他车架上单独对照。制动动画使用固定尺寸的局部示意件。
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

下表列出各代套件的手柄版本。圈刹架只列出有拉线手柄的套件。碟刹架默认选液压版，具备公路拉线手柄的系列还可搭配独立机械卡钳做结构对照。

| 套件 | 变速 | 液压碟刹手柄 | 公路拉线手柄 |
| --- | --- | --- | --- |
| Shimano DURA-ACE R9200 | Di2 | [ST-R9270](https://bike.shimano.com/en-NZ/products/components/pdp.P-ST-R9270-R.html) | [ST-R9250，有线 Di2](https://bike.shimano.com/en-NA/products/components/pdp.P-ST-R9250-R.html) |
| Shimano ULTEGRA R8100 | Di2 | [ST-R8171](https://bike.shimano.com/products/components/pdp.P-ST-R8171-R.html) | [ST-R8150，有线 Di2](https://bike.shimano.com/en-NA/products/components/pdp.P-ST-R8150-R.html) |
| Shimano 105 R7100 | Di2 或机械，分别选型 | [ST-R7170](https://bike.shimano.com/en-NA/products/components/pdp.P-ST-R7170-R.html) / [ST-R7120](https://bike.shimano.com/products/components/pdp.P-ST-R7120-L.html) | — |
| SRAM RED AXS E1 / Force AXS D2 | 电子 | [AXS HRD](https://support.sram.com/hc/en-us/articles/6226002912923-Are-there-12-speed-rim-brake-options) | 本图不含早期 eTap AXS 圈刹版本 |
| SRAM Rival 22 | 机械 | [Rival 22 HRD](https://www.sram.com/globalassets/document-hierarchy/spare-parts/spare-parts-catalog/2026-sram-spare-parts-catalog.pdf#page=22) | [Rival 22 DoubleTap](https://www.sram.com/globalassets/document-hierarchy/compatibility-map/road/compatibility-map-road-2018.pdf#page=2) |
| Campagnolo Super Record Wireless 12s | 电子 | [Ergopower Wireless DB](https://media.campagnolo.com/seecommerce/original/C-CL-SUPER-RECORD-DB-12S-TM6EN#page=3) | — |
| Campagnolo Chorus 12s | 机械 | [Ergopower DB](https://media.campagnolo.com/seecommerce/original/C-CL-CHORUS-12S-TM6EN#page=13) | [Ergopower 拉线版](https://media.campagnolo.com/seecommerce/original/C-CL-CHORUS-12S-TM6EN#page=13) |

### 制动面和驱动方式

| 选项 | 手柄和管路 | 轮端机构 | 摩擦面 |
| --- | --- | --- | --- |
| 液压碟刹（油压碟刹） | 主缸、储油腔和油管 | 油压推动对置活塞 | 花鼓上的碟片 |
| 线拉碟刹（机械碟刹） | 线头座、抗压外管和钢索 | 摇臂带动两侧压盘 | 花鼓上的碟片 |
| 拉线圈刹 | 线头座、外管和钢索 | 双枢轴夹臂带动刹车块 | 轮圈制动边 |

线拉碟刹取 [TRP Spyre 平装版](https://trpcycling.com/products/spyre) 的双边驱动结构。图中保留与液压卡钳相同的轮端基准，含前转换座、前 160 mm 和后 140 mm 碟片。钢索拉动银色摇臂，左右压盘各推进 0.92 mm，夹住厚度 1.86 mm 的示意摩擦带。行程、滚珠斜坡和座板外形经过简化。另有 [Shimano BR-RS305](https://bike.shimano.com/en-NA/products/components/pdp.P-BR-RS305-R.html) 一类单活塞机械卡钳。线拉油碟在卡钳处转为液压，这两类只作原理说明。

DURA-ACE、ULTEGRA、Rival 22 和 Chorus 的拉线手柄用于教学混搭。前两者保留有线 Di2。105 R7100 机械版的拉线负责变速，ST-R7120 依然驱动液压碟刹。切换卡钳不改变碟片或变速方式。全车选项按图鉴收录的手柄筛选，各系列的原配规格仍以厂商资料为准。

### 安装位置和命名

- **盘爪、曲柄、脚踏**分别对应 spider、crank arm、pedal。[SIGEYI AXO](https://www.sigeyishop.com/products-axo/) 测量盘爪处的扭矩。[SIGEYI 适配说明](https://www.sigeyishop.com/faq/)指出 Shimano 公路曲柄的盘爪与右臂连成一体。切换盘爪式时，模型借用选中牙盘的爪臂布局说明测量位置。曲柄贴片与脚踏轴心分别参考 [4iiii PRECISION](https://4iiii.com/products/precision-non-drive-ride-ready/) 和 [Garmin Rally](https://support.garmin.com/en-MY/?faq=HMHFxLoZnQ0FQM7isA3608)。功率关系式为 P = τ × ω，τ 是扭矩，ω 是角速度。
- **车架立管、座管、坐弓夹具**分别对应 seat tube、seatpost、saddle clamp。[Giant 车主手册](https://static.giant-bicycles.com/Manuals/English_1737390187.pdf#page=4)用于核对车架管名。Propel Advanced SL 采用 ISP，模型将延伸段并入车架，只拆顶部夹座。TCR Advanced Pro 保留插入式座管。选配共用示意管路，装配时仅显示接头附近的短线段。
- **双控手柄、曲柄组、筒轴、辐条帽**参照 Shimano 中文[弯把零件](https://bike.shimano.com/zh-CN/stories/article/shimano-cues-for-drop-bar.html)、[筒轴轮组](https://bike.shimano.com/zh-CN/products/components/pdp.P-WH-MT601-TL-R12-275.html)与[辐条系统](https://bike.shimano.com/zh-CN/technologies/details/optbal.html)。常用别称可搜索。锁鞋的双旋钮、鞋面和后跟支撑参考 [Shimano RC903](https://bike.shimano.com/en-NA/products/apparel/pdp.P-SH-RC903.html)。

### 轮圈、轮胎和辐条

- [Schwalbe 轮胎类型](https://www.schwalbe.com/en/technology-faq/tire-types/)区分传统管胎、配内胎的开口胎和真空胎。图鉴用「开口胎」表示配独立内胎的普通外胎。管胎配专用粘接床，无钩圈只展示适配的真空胎。[Schwalbe 配合表](https://www.schwalbe.com/media/f5/9b/3e/1716878352/Reifen_Felgenkombination_ETRTO_EN_%282%29.pdf)说明无钩圈即便使用内胎也要选兼容胎款。[Continental 说明](https://www.continental-tires.com/us/en/tire-knowledge/hookless-vs-hooked-rims/)要求同时遵守轮圈与轮胎限制。
- 教学选项中，15、17、18、19、20、21、23、25 mm 内宽对应的最小示例胎宽依次为 23、23、23、23、23、25、28、30 mm，无钩示例从 25 mm 起。选择较窄轮胎时优先保留胎宽并联动调整轮圈，选择较宽轮圈时优先保留内宽。该范围仅用于图形对照，不能据此判断特定产品可装、实际外宽、胎压或车架间隙。管胎截面独立使用弧形胎床。
- [ENVE](https://support.enve.com/hc/en-us/articles/360039854351-Spoke-Chart-and-Tension) 和 [DT Swiss ARC 1100 DB 80](https://www.dtswiss.com/en/support/product-support?matnr=WARC110AIDXCA12557) 示例采用内藏帽。无独立帽的粘接式示例参考 [Lightweight OBERMAYER EVO](https://lightweight.info/en/wheels/obermayerevo)。三种方案沿用相同的教学编法，区别在轮圈端。

## 九套传动的建模图板

以 [builds.json](../content/builds.json) 的九个可装车系列为单位，每套选取 16 张图，105 Di2 与机械版分别核对。下列 144 张套件图和另列的 12 张卡钳图均为外部参考，按图链接。图号与本地图板对应，网页和 GLB 不内嵌原图。参考包括装车、离车、局部特写和拆件状态。个别同系列不同齿比、车架或制动座的照片仅用于对照外形，实际齿数按图鉴所选组合。

| 系列 | 核对重点与处理 |
| --- | --- |
| R9200 | 保留短转接臂、阶梯形电机盖和双 11T 导轮。核对充电端、尾钩、内板与链路。 |
| R8100 | 以装车侧视和后上方照片核对蓝灰壳、折边外连杆、深色轴帽及开窗架板。 |
| 105 Di2 | 区分 RD-R7150 宽电机盖和机械版的线座，确认 FC-R7100 与机械版共用。 |
| 105 机械 | 核对 RD-R7100 上扬的调节筒、镂空导轮架、变速线和液压手柄。 |
| RED AXS E1 | 银色外梁与黑色上缘之间留窗，配金属盘爪下导轮，保留握套内侧按键。 |
| Force AXS D2 | 实心宽连杆和较小的下导轮。按双 12T 重新定位链条切线，核对单拨片和可拆电池。 |
| Rival 22 | 银黑机械本体、调节筒和双盘五爪。区分 DoubleTap 拉线版与较高的 HRD 握峰。 |
| Super Record Wireless 12s | 对照后拨下置电池、导轮架开孔与双按键，移除机械版拇指拨杆。 |
| Chorus 12s | 对照可见夹线端、导轮架长孔与拇指拨杆。核对液压与拉线版握套。 |

导轮与连杆的代际另参见 [SRAM 2025 备件目录第 5–6 页](https://www.sram.com/globalassets/document-hierarchy/spare-parts/spare-parts-catalog-archive/2025-sram-spare-parts-catalog.pdf#page=5)和 [RD-R8150 拆件图](https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-RD-R8150-4864A.pdf)。整车与细节共用后拨几何。装配脚本检查静态链条、飞轮和尾钩，并对三挡位置及两次过渡采样。照片不能确定制造公差、内部结构的完整尺寸或所有挡位下的链条啮合。

### 前后拨、牙盘与曲柄原图

按装车配置选用同代产品，105 两版共用 FC-R7100。下表链接到原始分辨率的照片或拆件图。工作文件内的「00 · 传动高清参考」列出更多角度与原始地址。套件场景第 625 帧起按 24 帧切换原图，可在图像编辑器中搜索 HD 查看细节。图片仅在本地供外形核对。

第 600、605、610、615、620 帧分别显示后拨、前拨、牙盘、右曲柄和左曲柄的对照图。画面左侧为实物，右侧为同角度模型渲染。照片缺少相机内参，使用轮廓和相对深度估计正交视角。右臂近景采用与牙盘一致的旋转和裁切。左臂另参考 [RED E1 双臂](https://www.sram.com/en/service/models/fc-red-assy-e1)、[Force D2 双臂](https://www.sram.com/en/service/models/fc-frc-assy-d2) 及下方 Rival 22 图板第 14 张。Force D2 Wide 照片仅用于参考臂身，未据此修改轴宽。两版模型共用相机和比例，数字只用于检查当前视图。

| 套件 | 后拨 | 前拨 | 牙盘与曲柄 | 拆件图或备件目录 |
| --- | --- | --- | --- | --- |
| DURA-ACE R9200 Di2 | [RD-R9250 · 2632×2632](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICRearDerailleur/cg4SHICRearDerailleurDi2spec/RD-R9250-shic219-primary_1.jpg>) | [FD-R9250 · 3180×3180](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICFrontDerailleur/cg4SHICFrontDerailleurDi2spec/FD-R9250-shic219-primary_1.jpg>) | [FC-R9200 · 2772×2772](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICCrankset/cg4SHICCrankset/FC-R9200-50-34T-shic219-primary_1.jpg>) · [左曲柄](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICCrankset/cg4SHICCrankset/FC-R9200-52-36T-shic219-primary_2.jpg>) | [RD](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-RD-R9250-4812.pdf>) · [FD](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-FD-R9250-4811.pdf>) · [FC](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-FC-R9200-4809A.pdf>) |
| ULTEGRA R8100 Di2 | [RD-R8150 · 2632×2632](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICRearDerailleur/cg4SHICRearDerailleurDi2spec/RD-R8150-primary_1.jpg>) | [FD-R8150 · 1800×1800](<https://images.bike24.com/i/mb/23/42/fa/shimano-ultegra-di2-fd-r8150-front-derailleur-1-1055780.jpg>) | [FC-R8100 · 1800×1800](<https://images.bike24.com/i/mb/d0/a0/aa/shimano-ultegra-fc-r8100-crankset-1a-1055877.jpg>) | [RD](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-RD-R8150-4864A.pdf>) · [FD](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-FD-R8150-4863.pdf>) · [FC](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-FC-R8100-4862A.pdf>) |
| 105 R7100 Di2 | [RD-R7150 · 2632×2632](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICRearDerailleur/cg4SHICRearDerailleurDi2spec/RD-R7150-shic219-primary_2.jpg>) | [FD-R7150 · 3180×3180](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICFrontDerailleur/cg4SHICFrontDerailleurDi2spec/FD-R7150-shic219-primary_2.jpg>) | [FC-R7100 · 2772×2772](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICCrankset/cg4SHICCrankset/FC-R7100-50-34T-shic6-primary_1.jpg>) · [左曲柄](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICCrankset/cg4SHICCrankset/FC-R7100-50-34T-shic6-primary_2.jpg>) | [RD](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-RD-R7150-4927C.pdf>) · [FD](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-FD-R7150-4926A.pdf>) · [FC](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-FC-R7100-4923A.pdf>) |
| 105 R7100 机械 | [RD-R7100 · 2632×2632](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICRearDerailleur/cg4SHICRearDerailleur/RD-R7100-shic219-primary_1.jpg>) | [FD-R7100 · 3180×3180](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICFrontDerailleur/cg4SHICFrontDerailleur/FD-R7100-F-shic219-primary_1.jpg>) | [FC-R7100 · 2772×2772](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICCrankset/cg4SHICCrankset/FC-R7100-50-34T-shic6-primary_1.jpg>) · [左曲柄](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICCrankset/cg4SHICCrankset/FC-R7100-50-34T-shic6-primary_2.jpg>) | [RD](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-RD-R7100-5037C.pdf>) · [FD](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-FD-R7100-5033.pdf>) · [FC](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/ev/ev/EV-FC-R7100-4923A.pdf>) |
| RED AXS E1 | [RD-RED-E-E1 · 1336×1336](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---rear/derailleurs---rear/rd-red-e-e1/productassets_rd-red-e-e1_fg/rd-red-axs-e1-max-36t-c-side.png>) | [FD-RED-E-E1 · 1336×1336](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---front/derailleurs---front/fd-red-e-e1/productassets_fd-red-e-e1_fg/fd-red-etap-axs-e1-braze-c-side.png>) | [FC-RED-E1 · 2672×1336](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/cranksets/cranksets/fc-red-e1/productassets_fc-red-e1_fg/am-fc-red-e1-dub-1725-dm-4835-c-side-s.png>) | [SRAM 2025](<https://www.sram.com/globalassets/document-hierarchy/spare-parts/spare-parts-catalog-archive/2025-sram-spare-parts-catalog.pdf>) |
| Force AXS D2 | [RD-FRC-E-D2 · 1336×1336](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---rear/derailleurs---rear/rd-force-e-d2/productassets_rd-frc-e-d2_fg/rd-force-etap-axs-d2-max-36t-c-side-s.png>) | [FD-FRC-E-D2 · 1336×1336](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---front/derailleurs---front/fd-force-e-d2/productassets_fd-frc-e-d2_fg/fd-force-axs-d2-braze-c-side-s.png>) | [FC-FRC-D2 · 2672×1336](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/cranksets/cranksets/fc-force-d2/productassets_fc-frc-d2_fg/fc-force-d2-dub-1725-4633-c-side-h.png>) | [SRAM 2025](<https://www.sram.com/globalassets/document-hierarchy/spare-parts/spare-parts-catalog-archive/2025-sram-spare-parts-catalog.pdf>) |
| Rival 22 | [Rival 22 WiFLi · 1000×1000](<https://www.cyclingboutique.in/cdn/shop/files/SRAM-Rear-Derailleurs-Rival-22-11-Speed-Black-Silver-Medium-Cage.jpg?v=1693826545>) | [Rival 22 Yaw · 1000×1000](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---front/derailleurs---front/fd-rival-b1/sramrival22yawfrontderailleur>) | [Rival 22 GXP · 1000×1000](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/cranksets/cranksets/fc-rival-2x11-a1/sramrival22crankset>) | [SRAM 2025](<https://www.sram.com/globalassets/document-hierarchy/spare-parts/spare-parts-catalog-archive/2025-sram-spare-parts-catalog.pdf>) |
| Super Record Wireless 12s | [Super Record WRL 12s · 2000×2000](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw62b1802e/images/hi-res-1/CRDSUPERRECORDWRLDB12S.standard.1.H1.jpg>) | [Super Record WRL 12s · 2000×2000](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwd1c87255/images/hi-res-1/CFDSUPERRECORDWRLDB12S.standard.1.H1.jpg>) | [Super Record WRL 12s · 2000×2000](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw06a225a1/images/hi-res-1/CFCSUPERRECORDWRLDB12S.standard.1.H1.jpg>) · [盘片背面](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwdc424517/images/hi-res-1/CFCSUPERRECORDWRLDB12S.standard.5.H1.jpg>) · [左曲柄](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwd599acde/images/hi-res-1/CFCSUPERRECORDWRLDB12S.standard.7.H1.jpg>) | [Campagnolo 2024](<https://www.campagnolo-sirer.cz/img/cms/Katalogy_nahradnich_dilu/Katalog%20nahradnich%20dilu%20Campagnolo%202024.pdf>) |
| Chorus 12s | [Chorus 12s · 2000×2000](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwca85b98f/images/hi-res-1/CRDCHORUS12S.standard.1.H1.jpg>) | [Chorus 12s · 2000×2000](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw93a25089/images/hi-res-1/CFDCHORUS12S.standard.1.H1.jpg>) | [Chorus 12s · 2000×2000](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwc4c674b5/images/hi-res-1/CFCCHORUS12S.standard.1.H1.jpg>) · [左曲柄](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwf350ac04/images/hi-res-1/CFCCHORUS12S.standard.3.H1.jpg>) | [Campagnolo 2024](<https://www.campagnolo-sirer.cz/img/cms/Katalogy_nahradnich_dilu/Katalog%20nahradnich%20dilu%20Campagnolo%202024.pdf>) |

Rival 22 以 WiFLi 中长导板为准，短架图仅对照上本体。Force 的第二张牙盘图用于对照盘爪，装车仍为 46/33。Campagnolo 目录按 PDF 页码查找，牙盘见第 2、4 页，后拨见第 5、7 页，前拨见第 8、10 页。SRAM 目录第 5–6、21、45–48 页可核对 AXS 导轮、电池、前拨和盘片。照片和拆件图不提供完整三维尺寸，外观、字标、材料与内部结构均为教学近似。

#### Shimano DURA-ACE R9200 Di2

- [01 后拨外侧](<https://www.competitivecyclist.com/images/items/1200/SHI/SHIU1EK/BLA.jpg>) · [02 内板与电机](<https://i.ebayimg.com/images/g/2jUAAOSw0kBm5J3j/s-l960.jpg>) · [03 导轮对线](<https://shoplineimg.com/5eb3ae2d0b81380012b21b9b/62b3e8cd2f09a50030befb30/800x.jpg>) · [04 拆下的连接件](<https://i.ebayimg.com/images/g/bIIAAOSwUWZnQyq4/s-l1200.jpg>)
- [05 前拨外板](<https://dassets.shimano.com/content/dam/global/cg1SHICCycling/final/products/cg2SHICComponent/cg3SHICFrontDerailleur/cg4SHICFrontDerailleurDi2spec/FD-R9250-shic219-primary_1.jpg>) · [06 握套侧面](<https://cdn.veloplus.ch/thumbor/GgVN8xXl7K2Fzw5jLtCs3WCQEsY%3D/fit-in/3600x2700/filters%3Acachevalid%282025-11-05T23%3A57%3A47.890983%29%3Astrip_icc%28%29%3Astrip_exif%28%29/cee/Artikelbilder/longtail/fuchs-movesa/69/69.80896_SE.jpeg>) · [07 刹把斜前](<https://woolyswheels.com.au/cdn/shop/files/st-r9270-l-lever_22314b7f-0cf3-46a7-b2ea-8cbd3ade6479.jpg?v=1771028839>) · [08 双臂正面](<https://storage.googleapis.com/media-bici-pro/1/2021/08/img_mbsh11.jpg>)
- [09 牙盘背面](<https://img.ricardostatic.ch/images/7568525d-c24c-4058-8362-2a2fc5442a0d/t_1000x750/shimano-dura-ace-fc-r9200-12-fach-kurbel>) · [10 前卡钳平装](<https://www.universalcycles.com/images/attributes/large/269170.jpg>) · [11 卡钳片槽](<https://images.bike24.com/i/mb/bb/0a/06/shimano-dura-ace-br-r9270-hydraulic-disc-brake-caliper-1-1053455.jpg>) · [12 飞轮侧斜](<https://www.highonbikes.com/cdn/shop/files/cs_r9200_cass3_1200x1200.jpg?v=1760970655>)
- [13 前拨装车](<https://cdn.mos.cms.futurecdn.net/QpoHkAAFAi7LpLDHP8Fa9P.jpg>) · [14 后拨俯视](<https://cdn.mos.cms.futurecdn.net/VB3RPq8UuMP5HTKGBtHpGk.jpg>) · [15 牙盘装车](<https://cdn.mos.cms.futurecdn.net/gYfDqqLsweMV9bfXwhTcH4.jpg>) · [16 飞轮装车](<https://savadeck-bike.com/cdn/shop/files/CS-R9200.jpg?v=1737453094&width=1080>)

#### Shimano ULTEGRA R8100 Di2

- [01 装车侧面](<https://www.rmcycles.co.uk/images/IMG_7171.JPG?format=webp&width=1920>) · [02 后上方壳盖](<https://wielrennen.s3.amazonaws.com/plaatjes/shimano-ultegra-8100-di2-fiets.jpg>) · [03 后拨离车](<https://i.ebayimg.com/images/g/KIEAAOSwXrloAWZ3/s-l1600.jpg>) · [04 内侧导轮](<https://i.ebayimg.com/images/g/O2UAAeSwWTVpF8VF/s-l1600.jpg>)
- [05 后拨端面](<https://www.brownssports.ca/cdn/shop/products/ScreenShot2022-05-11at8.04.31AM.png?v=1652270935&width=1445>) · [06 架板分离](<https://i.ebayimg.com/images/g/p64AAOSwoj5lzdfg/s-l1200.png>) · [07 前拨背面](<https://www.highonbikes.com/cdn/shop/files/fd_r8150_di2_2_1200x1200.jpg?v=1747842515>) · [08 前拨外板](<https://werideoncycling-shop.com/cdn/shop/products/DerailleuravantSHIMANOULTEGRAR8150Di212vitesses_1200x1200.jpg?v=1648039759>)
- [09 握套侧面](<https://cdn11.bigcommerce.com/s-tpvx4esvgk/images/stencil/1280x1280/products/184025/488150/ISTR8170RF_2__87579.1745447470.jpg?c=11>) · [10 刹把与卡钳](<https://www.pushbikes.co.nz/cdn/shop/files/Shimano-Ultegra-Di2-ST-R8170-STI-Shifter-with-Brake-IR8170DLRDSC170F-Pushbikes_1200x.jpg?v=1765409535>) · [11 四爪正面](<https://makeshop-multi-images.akamaized.net/worldcycle/itemimages/000000061606_VC0Gzvy.jpg>) · [12 曲柄斜视](<https://woolyswheels.com.au/cdn/shop/files/ultegra-cranks-2_20243758-eade-429b-851c-c49dcc5d2412.jpg?v=1706581317>)
- [13 连杆俯视](<https://thumbnails.rennrad-news.de/cache/2280_auto_1_1_0/44/aHR0cHM6Ly9mb3Rvcy5yZW5ucmFkLW5ld3MuZGUvZjMvNS81MzEvNTMxNjQ2LXJ1ZGU0ZHVmemlweC0yMDI4NzJfaXJtb19rZWl6ZXItb3JpZ2luYWwuanBn.jpg>) · [14 前拨座](<https://cdn.mos.cms.futurecdn.net/jLKRunXibw8PVpecJsdJ79.jpg>) · [15 导板上沿](<https://cdn.mos.cms.futurecdn.net/jwQS64jZgtNGfN8Bha8s3j-1600-80.jpg>) · [16 双盘链线](<https://cdn.shopify.com/s/files/1/0040/5251/6910/files/202868_irmo_keizer_1024x1024.jpg?v=1630429376>)

#### Shimano 105 R7100 Di2

- [01 后拨外侧](<https://www.materiel-velo.com/89359-large_default/derailleur-arriere-shimano-105-di2-12v-rd-r7150.jpg>) · [02 电机下缘](<https://www.middletowncycling.com/images/products/R/RD/rd-r7150-shic219-primary_2_750_750.jpeg?format=webp&width=1920>) · [03 后拨装车](<https://web-store.biciamore.jp/cdn/shop/files/PyPtI5YunOz9gLeWYAZXR3xsl6Np9JeN3tElIdEw_1800x1800.jpg?v=1727085244>) · [04 链条绕行](<https://hips.hearstapps.com/hmg-prod/images/105-v-rival-0052-63ffa5856dc9a.jpg?crop=0.668xw%3A1.00xh%3B0.150xw%2C0&resize=980%3A%2A>)
- [05 前拨正面](<https://bikestop.com.sg/cdn/shop/products/2_1741d814-9d36-4685-8518-221272312f4a_826x700.png?v=1677502981>) · [06 电机壳斜视](<https://auctions.c.yimg.jp/images.auctions.yahoo.co.jp/image/dr000/auc0202/user/36a1acb0d73074d839fabe27635d19dc10324951e55f6644ba263170f6e17b9c/i-img1200x900-17714993345826f78ccb54280.jpg>) · [07 右手柄斜前](<https://cdn.shoplightspeed.com/shops/623283/files/72507639/image.jpg>) · [08 左手柄侧前](<https://item-shopping.c.yimg.jp/i/n/cyclick_shimano-istr7170_2_d_20230909181706>)
- [09 曲柄相位](<https://www.brekkesport.no/images/thumbs/0024415_shimano-105-di2-r7100-skivebrems-gruppesett.jpeg>) · [10 左曲柄分离](<https://d1mgeijqpfaspl.cloudfront.net/uploads/component/media/321940/a00a89d0-e387-45c3-b0c2-938303e42366.webp>) · [11 后卡钳](<https://www.99bikes.co.uk/cdn/shop/files/brr7170r.webp?v=1741131064>) · [12 前卡钳带座](<https://www.99bikes.co.uk/cdn/shop/files/brr7170f.webp?v=1741131064>)
- [13 飞轮正面](<https://www.thebikevillage.com/46475-tm_thickbox_default/grupo-completo-shimano-105-di2-electronico.jpg>) · [14 盘齿装车](<https://c02.purpledshub.com/uploads/sites/39/2023/09/Shimano-105-Di2-R7100-groupset-09-fbab0f5.jpg?w=1200&webp=1>) · [15 整套装车](<https://cdn.shopify.com/s/files/1/0601/2957/5095/files/shimano-105-di2-16_1024x1024.jpg?v=1675073420>) · [16 飞轮后斜](<https://c02.purpledshub.com/uploads/sites/39/2023/09/Shimano-105-Di2-R7100-groupset-12-6eb117a.jpg>)

#### Shimano 105 R7100 机械

- [01 后拨顶面](<https://ep1.pinkbike.org/p4pb28946951/p4pb28946951.jpg>) · [02 回位弹簧](<https://i.ebayimg.com/images/g/wXgAAOSwFERlUfMS/s-l1600.jpg>) · [03 线座与连杆](<https://i.ebayimg.com/00/s/MTA2N1gxNjAw/z/1QgAAOSwIsRmPI7P/%24_57.JPG?set_id=880000500F>) · [04 后拨侧面](<https://cdn11.bigcommerce.com/s-tpvx4esvgk/images/stencil/1280x1280/products/168318/441595/IRDR7100_1__65181.1710130421.jpg?c=1>)
- [05 前拨与夹线臂](<https://bici.cc/cdn/shop/files/shimano-105-fd-r7100-12sp-front-derailleur-parts-front-derailleurs-1226689520.png?v=1773091270>) · [06 手柄斜前](<https://www.12gobiking.nl/m/catalog/product/s/h/shimano_105_12-speed_shifter_5_.png?profile=weltpixel_googlecards_product_image>) · [07 刹把正面](<https://c02.purpledshub.com/uploads/sites/39/2023/08/Shimano-105-ST-R712001-44d83ba.jpg?w=1200&webp=1>) · [08 拨片侧面](<https://www.cahabacycles.com/cdn/shop/files/LD0349-01.jpg?v=1737819722&width=5000>)
- [09 盘爪正面](<https://veloedge.co.uk/cdn/shop/files/fcr7100_5034.jpg?v=1761834370&width=1080>) · [10 左臂分离](<https://down-th.img.susercontent.com/file/th-11134207-7r98y-ll90lsqdcw8cea>) · [11 前卡钳侧面](<https://rondecycling.com/cdn/shop/files/57_22c01bec-e200-4d2e-b2b1-4f80f1cc4a20.jpg?v=1761334568&width=1200>) · [12 后卡钳接口](<https://rockandroad.cl/cdn/shop/files/S62900_800x.jpg?v=1759854765>)
- [13 飞轮外侧](<https://www.cyclop.in/cdn/shop/files/4_1-Cassette_JPG.jpg?v=1735277978>) · [14 整套装车](<https://hips.hearstapps.com/hmg-prod/images/shimano-105-12-speed-mechanical-0015-67b4f39d4bf2d.jpg>) · [15 盘片前斜](<https://img.bike-x.de/_/bg%3AFFFFFF/f%3Abest/h%3A1238/rt%3Afill/w%3A2200/plain/2069486.jpg>) · [16 前拨夹线座](<https://hips.hearstapps.com/hmg-prod/images/shimano-105-12-speed-mechanical-0022-67b4f89d692af.jpg?crop=0.668xw%3A1.00xh%3B0.158xw%2C0&resize=980%3A%2A>)

#### SRAM RED AXS E1

- [01 电池在位](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---rear/derailleurs---rear/rd-red-e-e1/productassets_rd-red-e-e1_fg/rd-red-axs-e1-max-36t-c-side.png>) · [02 后拨装车](<https://images.squarespace-cdn.com/content/v1/656a44edd3803042aaa14302/77ab02c3-7fbb-4176-8b22-356b0a78fc55/VBS%2BSRAM%2BRed%2BLaunch-50.JPG>) · [03 下导轮与链条](<https://cdn.shopify.com/s/files/1/0608/7684/9196/files/sram-axs-battery-detail.jpg?v=1775009973>) · [04 前拨外侧](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---front/derailleurs---front/fd-red-e-e1/productassets_fd-red-e-e1_fg/fd-red-etap-axs-e1-braze-c-side.png>)
- [05 前拨端面](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---front/derailleurs---front/fd-red-e-e1/productassets_fd-red-e-e1_fg/fd-red-etap-axs-e1-braze-c-3q-s.png>) · [06 前拨装车](<https://images.squarespace-cdn.com/content/v1/5e27f655da9a70176ef24141/6b64cf4f-f112-46ff-a6b2-509fdc383132/IMG_0809.jpeg>) · [07 握套斜前](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/shiftbrake-combo/ed-red-e1/productassets_ed-red-e1_fg/am-ed-red-axs-e1-sjc-rear-rt-f20-1800-c-lever-3q-s-v02.png>) · [08 内侧按键](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/shiftbrake-combo/ed-red-e1/productassets_ed-red-e1_fg/ed-red-axs-e1-sjd-frt-lft-f0-700-c-lever-3q-nds-s-v01.png>)
- [09 卡钳斜视](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/shiftbrake-combo/ed-red-e1/productassets_ed-red-e1_fg/ed-red-axs-e1-sjd-frt-lft-f0-700-c-caliper-3q-s-v01.png>) · [10 碟片与卡钳](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/shiftbrake-combo/ed-red-e1/productassets_ed-red-e1_fg/ed-red-axs-e1-sjd-frt-lft-f0-700-c-caliper-rotor-side-s-v01.png>) · [11 双盘直装](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/cranksets/cranksets/fc-red-e1/productassets_fc-red-e1_fg/am-fc-red-e1-dub-1725-dm-4835-c-side-s.png>) · [12 曲柄装车](<https://d1mgeijqpfaspl.cloudfront.net/uploads/component/media/290034/c3d4c1c9-2a96-4453-ab04-68a9bea41f88.webp?width=770>)
- [13 飞轮正面](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/cassettes/cassettes/cs-xg-1290-e1/productassets_cs-xg-1290-e1_fg/am-cs-xg-1290-e1-10-33-c-front-s.png>) · [14 飞轮台阶](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/cassettes/cassettes/cs-xg-1290-e1/productassets_cs-xg-1290-e1_fg/am-cs-xg-1290-e1-10-30-c-3q-s.png>) · [15 飞轮背面](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/cassettes/cassettes/cs-xg-1290-e1/productassets_cs-xg-1290-e1_fg/am-cs-xg-1290-e1-10-36-c-back-s-v01.png>) · [16 链板平面](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/chain-connectors/chains/cn-red-e1/productassets_cn-red-e1_fg/cn-red-e1-102li-c-side-h.png>)

#### SRAM Force AXS D2

- [01 电池在位](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---rear/derailleurs---rear/rd-force-e-d2/productassets_rd-frc-e-d2_fg/rd-force-etap-axs-d2-max-36t-c-side-s.png>) · [02 后拨斜上](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---rear/derailleurs---rear/rd-force-e-d2/productassets_rd-frc-e-d2_fg/rd-force-etap-axs-d2-max-36t-c-3q-s.png>) · [03 尾钩螺栓](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---rear/derailleurs---rear/rd-force-e-d2/productassets_rd-frc-e-d2_fg/rd-force-etap-axs-d2-max-36t-c-3qback-s.png>) · [04 后拨分解](<https://www.certini.co.uk/images/products/S/SR/sram-force-axs-d2-rear-derailleur-b-bolt-b-screw-steel-limit-screws-36-44t-ssp8093017-black.jpg?format=webp&width=1920>)
- [05 卸下电池](<https://d1mgeijqpfaspl.cloudfront.net/uploads/component/media/312612/3d9d637c-d626-46a2-8417-f25e68600d1c.webp>) · [06 前拨外侧](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---front/derailleurs---front/fd-force-e-d2/productassets_fd-frc-e-d2_fg/fd-force-axs-d2-braze-c-side-s.png>) · [07 前拨端面](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---front/derailleurs---front/fd-force-e-d2/productassets_fd-frc-e-d2_fg/fd-force-axs-d2-braze-c-3q-s.png>) · [08 前拨装车](<https://hips.hearstapps.com/hmg-prod/images/sram-force-2023-reskin-0016-63fe9bdd0fd86.jpg?crop=1.00xw%3A0.446xh%3B0%2C0.346xh&resize=2048%3A%2A>)
- [09 手柄外侧](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/shiftbrake-combo/ed-force-d2/productassets_ed-frc-d2_fg/ed-frc-axs-d2-sjd-rear-rt-f0-1300-c-lever-3q-s.png>) · [10 单拨片内侧](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/shiftbrake-combo/ed-force-d2/productassets_ed-frc-d2_fg/ed-frc-axs-d2-sjd-rear-lft-f0-1300-c-lever-side-s.png>) · [11 卡钳与安装座](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/shiftbrake-combo/ed-force-d2/productassets_ed-frc-d2_fg/ed-frc-axs-d2-sjd-rear-lft-f20-c-caliper-3q-s.png>) · [12 直装盘组](<https://cyclelimited.com/cdn/shop/files/20250630-Screenshot2025-06-30141117-Enhanced-SR.jpg?v=1751307226&width=3482>)
- [13 曲柄斜视](<https://product-cdn-frz.alltricks.com/large/990/513990/2513990/4943481>) · [14 整车传动](<https://www.sram.com/globalassets/publicsites/cms-story-pages/force-meet-the-range/full-bleed-images/SRAM-Force-AXS-Endurance-Road-Bike?format=jpg&quality=90&w=2880>) · [15 齿片阶差](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/cassettes/cassettes/cs-xg-1270-e1/productassets_cs-xg-1270-e1_fg/cs-xg-1270-e1-10-36-c-3q-s.png>) · [16 飞轮背架](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/cassettes/cassettes/cs-xg-1270-e1/productassets_cs-xg-1270-e1_fg/cs-xg-1270-e1-10-30-c-ndside-s.png>)

#### SRAM Rival 22

- [01 长架侧面](<https://www.cyclingboutique.in/cdn/shop/files/SRAM-Rear-Derailleurs-Rival-22-11-Speed-Black-Silver-Medium-Cage_1000x.jpg?v=1693826545>) · [02 导轮内侧](<https://i5.walmartimages.com/seo/SRAM-Rival-22-Rear-Derailleur-11-Speed-Short-Cage-Black-Silver_671f640f-34f1-48f7-8bf4-8918d8f261d0.3cf48a3862a104f3108238d61f1d5231.jpeg>) · [03 线座斜视](<https://www.fitnet.com.ar/img/articulos/cambio_trasero_de_bicicleta_de_ruta_sram_rival_22_11_velocid_imagen1.jpg>) · [04 前拨导板](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/derailleurs---front/derailleurs---front/fd-rival-b1/sramrival22yawfrontderailleur?w=1336>)
- [05 防掉链器分离](<https://d1mgeijqpfaspl.cloudfront.net/uploads/component/media/290301/1c3f7187-b4da-48aa-ba03-a36093a34dc8.webp?width=770>) · [06 夹线臂装车](<https://velo-cdn.outsideonline.com/wp-content/uploads/2014/06/DSCF2939-660x440.jpg?width=1200>) · [07 拉线手柄一对](<https://www.cyclingboutique.in/cdn/shop/files/SRAM-Shifters-Rival-22-2x11-Speed-2_1200x1200.jpg?v=1693722028>) · [08 拨片内侧](<https://ep1.pinkbike.org/p4pb26881588/p4pb26881588.jpg>)
- [09 刹把正面](<https://i5.walmartimages.com/seo/SRAM-Rival-22-DoubleTap-Right-Lever-for-Cable-Actuated-Brakes_74e23e8a-7271-4467-a488-6303ea2f78d0.6b9b32a12d0c032c37ff686143e4b01e.jpeg>) · [10 液压手柄与卡钳](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/shiftbrake-combo/shiftbrake-hrd/sb-rival-hydraulicroaddisc-a1/productassets_sb-riv-hrd-a1_fg/rivalhrdfmleverandcaliper.jpg>) · [11 卡钳平装面](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/shiftbrake-combo/shiftbrake-hrd/sb-rival-hydraulicroaddisc-a1/productassets_sb-riv-hrd-a1_fg/rivalhrdcaliper.jpg>) · [12 卡钳接头](<https://www.sram.com/globalassets/image-hierarchy/sram-product-root-images/shiftbrake-combo/shiftbrake-hrd/sb-rival-hydraulicroaddisc-a1/productassets_sb-riv-hrd-a1_fg/rivalhrdleverandcaliper.jpg>)
- [13 五爪斜视](<https://www.bikeparts.com/images3/xlarge/CK4944.jpg>) · [14 双臂分离](<https://i.ebayimg.com/00/s/MTYwMFgxNjAw/z/neIAAOSw-idlQ-Yr/%24_57.JPG?set_id=8800005007>) · [15 牙盘装车](<https://keyassets.timeincuk.net/inspirewp/live/wp-content/uploads/sites/2/2014/06/SRAM-Rival22-20140612-015.jpg>) · [16 盘片镂空](<https://res.cloudinary.com/delius-klasing/image/upload/v1639687660/tour/e0e987a7d9df7b22d572e591f0479020be968dcb_ebbda0a98abc2a426b8113dfd8ce0403.jpg>)

#### Campagnolo Super Record Wireless 12s

- [01 后拨外侧](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw62b1802e/images/hi-res-1/CRDSUPERRECORDWRLDB12S.standard.1.H1.jpg>) · [02 连杆后斜](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwbbf9f05b/images/hi-res-1/CRDSUPERRECORDWRLDB12S.standard.2.H1.jpg>) · [03 导轮内侧](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw4770fe2f/images/hi-res-1/CRDSUPERRECORDWRLDB12S.standard.3.H1.jpg>) · [04 后拨装车](<https://cdn.mos.cms.futurecdn.net/ndXQj6ZnE97LMP42Bpr5An-1200-80.jpg>)
- [05 电池拆下](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw03a65f14/images/hi-res-1/CPOSUPERRECORDWRLDB12S.standard.1.H1.jpg>) · [06 卡扣打开](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwd39b4fc6/images/hi-res-1/CPOSUPERRECORDWRLDB12S.standard.3.H1.jpg>) · [07 前拨斜前](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwe403baf8/images/hi-res-1/CFDSUPERRECORDWRLDB12S.standard.3.H1.jpg>) · [08 前拨装车](<https://cdn.mos.cms.futurecdn.net/WWpanJVP82sMJyEqt8iqvb.jpg>)
- [09 双按键侧面](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwe576e575/images/hi-res-1/CCLSUPERRECORDWRLDB12S.standard.1.H1.jpg>) · [10 刹把正面](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwfe50ae27/images/hi-res-1/CCLSUPERRECORDWRLDB12S.standard.2.H1.jpg>) · [11 曲柄斜视](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw9b4ac48b/images/hi-res-1/CFCSUPERRECORDWRLDB12S.standard.2.H1.jpg>) · [12 轴端侧面](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwb65ccfec/images/hi-res-1/CFCSUPERRECORDWRLDB12S.standard.4.H1.jpg>)
- [13 卡钳外侧](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw819a751d/images/hi-res-1/CCPSUPERRECORDWRLDB12S.standard.1.H1.jpg>) · [14 来令片插销](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw9378b116/images/hi-res-1/CCPSUPERRECORDWRLDB12S.standard.2.H1.jpg>) · [15 飞轮阶差](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwdbe4a000/images/hi-res-1/CCSSUPERRECORDWRLDB12S.standard.3.H1.jpg>) · [16 小齿片分离](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw13e6760b/images/hi-res-1/CCSSUPERRECORDWRLDB12S.standard.4.H1.jpg>)

#### Campagnolo Chorus 12s

- [01 后拨侧面](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwca85b98f/images/hi-res-1/CRDCHORUS12S.standard.1.H1.jpg>) · [02 外连杆近照](<https://velomine.com/cdn/shop/files/Chorusrear2.png?v=1684429236&width=1445>) · [03 飞轮与后拨装车](<https://cdn.mos.cms.futurecdn.net/HgKaUTAoYa67V4CgbhKSN7.jpg>) · [04 前拨线臂](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw93a25089/images/hi-res-1/CFDCHORUS12S.standard.1.H1.jpg>)
- [05 液压手柄正面](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw3195e998/images/hi-res-1/CCLCHORUSDB12S.standard.1.H1.jpg>) · [06 握套斜前](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw638bcc2e/images/hi-res-1/CCLCHORUSDB12S.standard.2.H1.jpg>) · [07 拉线手柄](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw2d117b54/images/hi-res-1/CCLCHORUS12S.standard.2.H1.jpg>) · [08 牙盘侧面](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwc4c674b5/images/hi-res-1/CFCCHORUS12S.standard.1.H1.jpg>)
- [09 盘爪斜前](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwd0df739d/images/hi-res-1/CFCCHORUS12S.standard.2.H1.jpg>) · [10 左曲柄分离](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwf350ac04/images/hi-res-1/CFCCHORUS12S.standard.3.H1.jpg>) · [11 卡钳与转换座](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw81d0cc93/images/hi-res-1/CCPSUPERRECORDDB12S.standard.1.H1.jpg>) · [12 后卡钳进油口](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwdf66aaa1/images/hi-res-1/CCPSUPERRECORDDB12S.standard.2.H1.jpg>)
- [13 飞轮阶差](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw25047005/images/hi-res-1/CCSCHORUS12S.standard.1.H1.jpg>) · [14 圈刹夹臂](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dw670959ca/images/hi-res-1/CBRCHORUS12S.standard.1.H1.jpg>) · [15 圈刹正面](<https://www.campagnolo.com/dw/image/v2/BJSG_PRD/on/demandware.static/-/Sites-cmp-master-catalog/default/dwef84d348/images/hi-res-1/CBRCHORUS12S.standard.2.H1.jpg>) · [16 离车全套](<https://velomine.com/cdn/shop/products/chorus_6_pc1.jpg?v=1678133656>)

#### TRP Spyre 双边线拉碟刹

- [01 平装支架](<https://trpcycling.com/cdn/shop/files/SpyreFM.jpg>) · [02 前后钳](<https://i.ebayimg.com/images/g/rTcAAOSwEWxl9~0V/s-l1600.jpg>) · [03 转换座侧面](<https://ep1.pinkbike.org/p4pb23938020/p4pb23938020.jpg>) · [04 摇臂斜视](<https://fortnine.ca/media/catalog/product/cache/3106cf6870ef61da8313fd82d69c8643/catalogimages/trp/spyre-flat-mount-mechanical-disc-brake-caliper-front-rear-abmd000033.jpg>)
- [05 前后钳实拍](<https://bikemarkt-images.mtb-news.de/ls/66/6661/6661965-large.jpg>) · [06 夹线端](<https://www.buzaglo.nl/userdata/artikelen/trp-spyre-fm-md-610-mechanical-disc-brake-caliper-rear-black-8883-en-G.jpg?h=4a65a28b-7e32-4d66-8bcc-30b1a0f2d09b>) · [07 滚珠与压盘拆分](<https://www.rennrad-news.de/forum/attachments/pxl_20211119_130027248-jpg.1040966/>) · [08 来令片取出](<https://i.imgur.com/jAENOiS.jpg>)
- [09 销与弹簧](<https://item-shopping.c.yimg.jp/i/n/cycleparadisestore_cps-2502176820-pa-037672459_8_d_20250217110925>) · [10 双边受力示意](<https://rosiir.com/5800-large_default/trp-spyre-flat-mount-scheibenbremse-rennradmtb-160mm-f5-adapter-vorne.jpg>) · [11 柱装壳体对照](<https://cdn.shoplightspeed.com/shops/623283/files/70840538/trp-trp-spyre-mechanical-disc-brake.jpg>) · [12 调节端近照](<https://contents.mediadecathlon.com/p2632700/k%245c9988df1cfb1f1a85e49ac8ff6a8ddc/picture.jpg?f=3000x0&format=auto>)
