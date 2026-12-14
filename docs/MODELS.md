# 公路车模型清单

Blender 3.6.10 生成，Meshopt 压缩。共 103 个 GLB，72,353,544 字节，含各系列重复使用的 90 段动画。三角面包含文件里的互斥装配选项。整车在导出时保留完整的碟片倒角与开孔、握套曲面和链条滚子。只在原始整车超过上限时尝试减面，锁定网格边界并跳过印刷文字。网格压缩后仍会剔除量化产生的退化面。

默认首次打开只加载 bike.glb。整车自带 Shimano FREEZA 碟片，换成其他碟片时只加载对应的 options/rotor-*.glb。detail/caliper.glb 展示液压卡钳，detail/cable-caliper.glb 展示线拉卡钳。两种碟刹共用轮端安装座与碟片，分别使用油管与钢索。detail/rotor.glb 收录六种碟片，detail/chain.glb 收录六种链条，每次只显示一种。更换车架和传动时保留整车动画节点，只替换其下的网格。选中刹变手柄、前拨、后拨、牙盘或飞轮的细节时，按当前套件加载相应的细节文件。默认车架是 Specialized Tarmac SL8，默认套件为 Shimano DURA-ACE R9200 Di2。

## 三角面上限

上限由 [scripts/glb.mjs](../scripts/glb.mjs) 统一定义，按单个 GLB 统计。整车包含未同时显示的多种配置，屏幕实际绘制的面数随选件和视角变化。

| 资源 | 三角面上限 | 压缩后大小上限 |
| --- | ---: | ---: |
| 整车 L0–L2 | 1,200,000 | 8,000,000 字节 |
| 普通细节 L3 | 600,000 | 4,000,000 字节 |
| 花鼓细节 L3 | 800,000 | 4,000,000 字节 |

## 整车与结构场景

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [bike.glb](../public/models/bike.glb) | 7,119,704 | 999,318 | L1_explode、L2_cockpit、L2_frameset、L2_groupset、L2_pedals、L2_saddle、L2_wheelset |
| [detail/cable-caliper.glb](../public/models/detail/cable-caliper.glb) | 193,376 | 18,388 | L3_explode、mech_cable_disc |
| [detail/caliper.glb](../public/models/detail/caliper.glb) | 197,116 | 21,644 | L3_explode、mech_brake |
| [detail/cassette.glb](../public/models/detail/cassette.glb) | 406,624 | 38,560 | L3_explode |
| [detail/chain.glb](../public/models/detail/chain.glb) | 585,728 | 93,920 | L3_explode |
| [detail/crankset-bb.glb](../public/models/detail/crankset-bb.glb) | 400,532 | 47,636 | L3_explode |
| [detail/front-derailleur.glb](../public/models/detail/front-derailleur.glb) | 110,900 | 10,880 | L3_explode |
| [detail/headset.glb](../public/models/detail/headset.glb) | 201,700 | 26,214 | L3_explode |
| [detail/hub-dt-ratchet.glb](../public/models/detail/hub-dt-ratchet.glb) | 903,680 | 109,798 | L3_explode、mech_drive、mech_coast |
| [detail/hub-enve.glb](../public/models/detail/hub-enve.glb) | 761,872 | 92,340 | L3_explode、mech_drive、mech_coast |
| [detail/hub-onyx.glb](../public/models/detail/hub-onyx.glb) | 170,172 | 16,680 | mech_drive、L3_explode、mech_coast |
| [detail/hub-pawl.glb](../public/models/detail/hub-pawl.glb) | 257,040 | 29,076 | mech_drive、L3_explode、mech_coast |
| [detail/hub-shimano.glb](../public/models/detail/hub-shimano.glb) | 437,148 | 59,720 | L3_explode、mech_drive、mech_coast |
| [detail/pedal-cleat.glb](../public/models/detail/pedal-cleat.glb) | 299,040 | 31,300 | L3_explode、mech_clip |
| [detail/rear-derailleur.glb](../public/models/detail/rear-derailleur.glb) | 338,096 | 41,357 | L3_explode、mech_shift |
| [detail/rotor.glb](../public/models/detail/rotor.glb) | 1,889,824 | 290,038 | L3_explode |
| [detail/rim-brake.glb](../public/models/detail/rim-brake.glb) | 122,428 | 11,256 | L3_explode、mech_rim_brake |
| [detail/rim-section.glb](../public/models/detail/rim-section.glb) | 164,344 | 21,008 | L3_explode |
| [detail/saddle-layers.glb](../public/models/detail/saddle-layers.glb) | 868,332 | 68,868 | L3_explode |
| [detail/shifter.glb](../public/models/detail/shifter.glb) | 235,136 | 29,700 | L3_explode |
| [detail/valves.glb](../public/models/detail/valves.glb) | 850,240 | 133,736 | L3_explode |

## 车架、套件、把组、轮组与碟片替换网格

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [options/105-di2.glb](../public/models/options/105-di2.glb) | 1,821,688 | 248,955 | 继承整车动画 |
| [options/105.glb](../public/models/options/105.glb) | 1,830,620 | 249,031 | 继承整车动画 |
| [options/ab02.glb](../public/models/options/ab02.glb) | 684,616 | 103,343 | 继承整车动画 |
| [options/ab03.glb](../public/models/options/ab03.glb) | 756,360 | 113,433 | 继承整车动画 |
| [options/aeroad.glb](../public/models/options/aeroad.glb) | 1,020,136 | 155,531 | 继承整车动画 |
| [options/black-2833.glb](../public/models/options/black-2833.glb) | 468,100 | 71,540 | 继承整车动画 |
| [options/black-45.glb](../public/models/options/black-45.glb) | 457,852 | 71,540 | 继承整车动画 |
| [options/black-4858.glb](../public/models/options/black-4858.glb) | 448,312 | 70,660 | 继承整车动画 |
| [options/black-62.glb](../public/models/options/black-62.glb) | 448,068 | 71,356 | 继承整车动画 |
| [options/black-five.glb](../public/models/options/black-five.glb) | 451,820 | 85,280 | 继承整车动画 |
| [options/black-integrated.glb](../public/models/options/black-integrated.glb) | 688,244 | 104,069 | 继承整车动画 |
| [options/black-road.glb](../public/models/options/black-road.glb) | 444,136 | 58,046 | 继承整车动画 |
| [options/caad12.glb](../public/models/options/caad12.glb) | 1,334,644 | 208,919 | 继承整车动画 |
| [options/chorus.glb](../public/models/options/chorus.glb) | 1,854,540 | 249,106 | 继承整车动画 |
| [options/dogma.glb](../public/models/options/dogma.glb) | 1,141,424 | 146,510 | 继承整车动画 |
| [options/factor-one.glb](../public/models/options/factor-one.glb) | 1,366,400 | 213,117 | 继承整车动画 |
| [options/force.glb](../public/models/options/force.glb) | 1,918,020 | 256,063 | 继承整车动画 |
| [options/hb04.glb](../public/models/options/hb04.glb) | 708,468 | 101,748 | 继承整车动画 |
| [options/hyper-62.glb](../public/models/options/hyper-62.glb) | 443,820 | 69,212 | 继承整车动画 |
| [options/litening.glb](../public/models/options/litening.glb) | 1,068,808 | 160,761 | 继承整车动画 |
| [options/madone.glb](../public/models/options/madone.glb) | 958,164 | 142,737 | 继承整车动画 |
| [options/monza.glb](../public/models/options/monza.glb) | 1,332,712 | 205,774 | 继承整车动画 |
| [options/o2-vam.glb](../public/models/options/o2-vam.glb) | 1,177,368 | 175,776 | 继承整车动画 |
| [options/one-bar.glb](../public/models/options/one-bar.glb) | 767,940 | 109,435 | 继承整车动画 |
| [options/orca.glb](../public/models/options/orca.glb) | 872,036 | 129,615 | 继承整车动画 |
| [options/ostro-vam.glb](../public/models/options/ostro-vam.glb) | 1,374,644 | 197,909 | 继承整车动画 |
| [options/propel.glb](../public/models/options/propel.glb) | 948,148 | 150,989 | 继承整车动画 |
| [options/reacto.glb](../public/models/options/reacto.glb) | 1,034,464 | 154,461 | 继承整车动画 |
| [options/record.glb](../public/models/options/record.glb) | 1,774,692 | 237,849 | 继承整车动画 |
| [options/red.glb](../public/models/options/red.glb) | 1,925,400 | 258,586 | 继承整车动画 |
| [options/road-logic.glb](../public/models/options/road-logic.glb) | 1,346,536 | 201,361 | 继承整车动画 |
| [options/rotor-campagnolo.glb](../public/models/options/rotor-campagnolo.glb) | 530,556 | 83,510 | 继承整车动画 |
| [options/rotor-centerline.glb](../public/models/options/rotor-centerline.glb) | 296,156 | 47,080 | 继承整车动画 |
| [options/rotor-floating.glb](../public/models/options/rotor-floating.glb) | 769,736 | 117,906 | 继承整车动画 |
| [options/rotor-paceline.glb](../public/models/options/rotor-paceline.glb) | 618,028 | 94,536 | 继承整车动画 |
| [options/rotor-wave.glb](../public/models/options/rotor-wave.glb) | 602,700 | 92,364 | 继承整车动画 |
| [options/rival.glb](../public/models/options/rival.glb) | 1,825,240 | 251,426 | 继承整车动画 |
| [options/s5.glb](../public/models/options/s5.glb) | 1,097,696 | 167,586 | 继承整车动画 |
| [options/sl5.glb](../public/models/options/sl5.glb) | 1,428,948 | 225,577 | 继承整车动画 |
| [options/tcr.glb](../public/models/options/tcr.glb) | 885,040 | 133,429 | 继承整车动画 |
| [options/ultegra.glb](../public/models/options/ultegra.glb) | 1,851,160 | 253,188 | 继承整车动画 |
| [options/v4rs.glb](../public/models/options/v4rs.glb) | 969,640 | 144,434 | 继承整车动画 |

## 按套件切换的细节模型

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [variants/105-cassette.glb](../public/models/variants/105-cassette.glb) | 414,948 | 39,324 | L3_explode |
| [variants/105-crankset-bb.glb](../public/models/variants/105-crankset-bb.glb) | 387,400 | 47,503 | L3_explode |
| [variants/105-di2-cassette.glb](../public/models/variants/105-di2-cassette.glb) | 414,948 | 39,324 | L3_explode |
| [variants/105-di2-crankset-bb.glb](../public/models/variants/105-di2-crankset-bb.glb) | 387,400 | 47,503 | L3_explode |
| [variants/105-di2-front-derailleur.glb](../public/models/variants/105-di2-front-derailleur.glb) | 113,316 | 11,160 | L3_explode |
| [variants/105-di2-rear-derailleur.glb](../public/models/variants/105-di2-rear-derailleur.glb) | 339,108 | 41,436 | L3_explode、mech_shift |
| [variants/105-di2-shifter.glb](../public/models/variants/105-di2-shifter.glb) | 242,904 | 29,700 | L3_explode |
| [variants/105-front-derailleur.glb](../public/models/variants/105-front-derailleur.glb) | 128,020 | 12,952 | L3_explode |
| [variants/105-rear-derailleur.glb](../public/models/variants/105-rear-derailleur.glb) | 320,936 | 38,584 | L3_explode、mech_shift |
| [variants/105-shifter.glb](../public/models/variants/105-shifter.glb) | 255,408 | 30,948 | L3_explode |
| [variants/chorus-cassette.glb](../public/models/variants/chorus-cassette.glb) | 435,700 | 41,540 | L3_explode |
| [variants/chorus-crankset-bb.glb](../public/models/variants/chorus-crankset-bb.glb) | 444,688 | 52,583 | L3_explode |
| [variants/chorus-front-derailleur.glb](../public/models/variants/chorus-front-derailleur.glb) | 122,084 | 11,840 | L3_explode |
| [variants/chorus-rear-derailleur.glb](../public/models/variants/chorus-rear-derailleur.glb) | 303,244 | 35,543 | L3_explode、mech_shift |
| [variants/chorus-shifter.glb](../public/models/variants/chorus-shifter.glb) | 257,436 | 31,196 | L3_explode |
| [variants/force-cassette.glb](../public/models/variants/force-cassette.glb) | 377,588 | 35,832 | L3_explode |
| [variants/force-crankset-bb.glb](../public/models/variants/force-crankset-bb.glb) | 477,208 | 56,402 | L3_explode |
| [variants/force-front-derailleur.glb](../public/models/variants/force-front-derailleur.glb) | 125,820 | 11,952 | L3_explode |
| [variants/force-rear-derailleur.glb](../public/models/variants/force-rear-derailleur.glb) | 315,084 | 36,697 | L3_explode、mech_shift |
| [variants/force-shifter.glb](../public/models/variants/force-shifter.glb) | 241,104 | 29,608 | L3_explode |
| [variants/record-cassette.glb](../public/models/variants/record-cassette.glb) | 384,228 | 36,188 | L3_explode |
| [variants/record-crankset-bb.glb](../public/models/variants/record-crankset-bb.glb) | 421,528 | 48,913 | L3_explode |
| [variants/record-front-derailleur.glb](../public/models/variants/record-front-derailleur.glb) | 110,828 | 10,440 | L3_explode |
| [variants/record-rear-derailleur.glb](../public/models/variants/record-rear-derailleur.glb) | 305,864 | 35,672 | L3_explode、mech_shift |
| [variants/record-shifter.glb](../public/models/variants/record-shifter.glb) | 247,040 | 30,344 | L3_explode |
| [variants/red-cassette.glb](../public/models/variants/red-cassette.glb) | 384,760 | 35,788 | L3_explode |
| [variants/red-crankset-bb.glb](../public/models/variants/red-crankset-bb.glb) | 475,812 | 57,042 | L3_explode |
| [variants/red-front-derailleur.glb](../public/models/variants/red-front-derailleur.glb) | 126,404 | 11,952 | L3_explode |
| [variants/red-rear-derailleur.glb](../public/models/variants/red-rear-derailleur.glb) | 312,496 | 36,596 | L3_explode、mech_shift |
| [variants/red-shifter.glb](../public/models/variants/red-shifter.glb) | 243,708 | 29,920 | L3_explode |
| [variants/rival-cassette.glb](../public/models/variants/rival-cassette.glb) | 382,200 | 36,136 | L3_explode |
| [variants/rival-crankset-bb.glb](../public/models/variants/rival-crankset-bb.glb) | 438,312 | 55,806 | L3_explode |
| [variants/rival-front-derailleur.glb](../public/models/variants/rival-front-derailleur.glb) | 114,156 | 11,072 | L3_explode |
| [variants/rival-rear-derailleur.glb](../public/models/variants/rival-rear-derailleur.glb) | 278,720 | 32,380 | L3_explode、mech_shift |
| [variants/rival-shifter.glb](../public/models/variants/rival-shifter.glb) | 256,068 | 30,948 | L3_explode |
| [variants/ultegra-cassette.glb](../public/models/variants/ultegra-cassette.glb) | 421,724 | 39,844 | L3_explode |
| [variants/ultegra-crankset-bb.glb](../public/models/variants/ultegra-crankset-bb.glb) | 402,516 | 48,361 | L3_explode |
| [variants/ultegra-front-derailleur.glb](../public/models/variants/ultegra-front-derailleur.glb) | 109,728 | 10,880 | L3_explode |
| [variants/ultegra-rear-derailleur.glb](../public/models/variants/ultegra-rear-derailleur.glb) | 341,664 | 41,511 | L3_explode、mech_shift |
| [variants/ultegra-shifter.glb](../public/models/variants/ultegra-shifter.glb) | 235,332 | 29,700 | L3_explode |
