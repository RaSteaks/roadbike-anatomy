# 公路车模型清单

Blender 3.6.10 生成，Meshopt 压缩。共 92 个 GLB，59,081,968 字节，含各系列重复使用的 86 段动画。三角面包含文件里的互斥装配选项。仅整车在网页压缩前简化三角面并锁定网格边界。独立细节和替换件保留原始拓扑。

默认首次打开只加载 bike.glb。更换车架和传动时保留整车动画节点，只替换其下的网格。选中刹变手柄、前拨、后拨、牙盘或飞轮的细节时，按当前套件加载相应的细节文件。默认车架是 Specialized Tarmac SL8，默认套件为 Shimano DURA-ACE R9200 Di2。

## 整车与结构场景

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [bike.glb](../public/models/bike.glb) | 4,925,628 | 581,168 | L1_explode、L2_cockpit、L2_frameset、L2_groupset、L2_pedals、L2_saddle、L2_wheelset |
| [detail/caliper.glb](../public/models/detail/caliper.glb) | 205,264 | 19,756 | L3_explode、mech_brake |
| [detail/cassette.glb](../public/models/detail/cassette.glb) | 421,952 | 38,560 | L3_explode |
| [detail/chain.glb](../public/models/detail/chain.glb) | 121,896 | 13,816 | L3_explode |
| [detail/crankset-bb.glb](../public/models/detail/crankset-bb.glb) | 411,672 | 46,280 | L3_explode |
| [detail/front-derailleur.glb](../public/models/detail/front-derailleur.glb) | 118,684 | 10,432 | L3_explode |
| [detail/headset.glb](../public/models/detail/headset.glb) | 207,940 | 24,598 | L3_explode |
| [detail/hub-dt-ratchet.glb](../public/models/detail/hub-dt-ratchet.glb) | 1,006,072 | 109,798 | L3_explode、mech_drive、mech_coast |
| [detail/hub-enve.glb](../public/models/detail/hub-enve.glb) | 831,612 | 91,604 | L3_explode、mech_drive、mech_coast |
| [detail/hub-onyx.glb](../public/models/detail/hub-onyx.glb) | 191,824 | 16,296 | mech_drive、L3_explode、mech_coast |
| [detail/hub-pawl.glb](../public/models/detail/hub-pawl.glb) | 284,084 | 28,372 | mech_drive、L3_explode、mech_coast |
| [detail/hub-shimano.glb](../public/models/detail/hub-shimano.glb) | 480,052 | 59,720 | L3_explode、mech_drive、mech_coast |
| [detail/pedal-cleat.glb](../public/models/detail/pedal-cleat.glb) | 302,740 | 29,160 | L3_explode、mech_clip |
| [detail/rear-derailleur.glb](../public/models/detail/rear-derailleur.glb) | 298,964 | 31,036 | L3_explode、mech_shift |
| [detail/rim-brake.glb](../public/models/detail/rim-brake.glb) | 125,884 | 11,128 | L3_explode、mech_rim_brake |
| [detail/rim-section.glb](../public/models/detail/rim-section.glb) | 167,476 | 20,976 | L3_explode |
| [detail/saddle-layers.glb](../public/models/detail/saddle-layers.glb) | 790,000 | 60,956 | L3_explode |
| [detail/shifter.glb](../public/models/detail/shifter.glb) | 185,068 | 19,692 | L3_explode |

## 车架、套件、把组与轮组替换网格

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [options/105-di2.glb](../public/models/options/105-di2.glb) | 1,763,256 | 222,836 | 继承整车动画 |
| [options/105.glb](../public/models/options/105.glb) | 1,804,108 | 227,564 | 继承整车动画 |
| [options/ab02.glb](../public/models/options/ab02.glb) | 557,052 | 82,026 | 继承整车动画 |
| [options/ab03.glb](../public/models/options/ab03.glb) | 630,384 | 91,858 | 继承整车动画 |
| [options/aeroad.glb](../public/models/options/aeroad.glb) | 1,000,568 | 159,140 | 继承整车动画 |
| [options/black-2833.glb](../public/models/options/black-2833.glb) | 511,272 | 72,588 | 继承整车动画 |
| [options/black-45.glb](../public/models/options/black-45.glb) | 499,444 | 72,588 | 继承整车动画 |
| [options/black-4858.glb](../public/models/options/black-4858.glb) | 503,464 | 75,868 | 继承整车动画 |
| [options/black-62.glb](../public/models/options/black-62.glb) | 515,540 | 76,140 | 继承整车动画 |
| [options/black-five.glb](../public/models/options/black-five.glb) | 493,772 | 90,000 | 继承整车动画 |
| [options/black-integrated.glb](../public/models/options/black-integrated.glb) | 559,576 | 82,520 | 继承整车动画 |
| [options/black-road.glb](../public/models/options/black-road.glb) | 387,232 | 49,828 | 继承整车动画 |
| [options/chorus.glb](../public/models/options/chorus.glb) | 1,835,536 | 227,800 | 继承整车动画 |
| [options/dogma.glb](../public/models/options/dogma.glb) | 1,171,676 | 150,454 | 继承整车动画 |
| [options/factor-one.glb](../public/models/options/factor-one.glb) | 1,352,972 | 219,119 | 继承整车动画 |
| [options/force.glb](../public/models/options/force.glb) | 1,907,380 | 236,608 | 继承整车动画 |
| [options/hb04.glb](../public/models/options/hb04.glb) | 550,836 | 81,072 | 继承整车动画 |
| [options/hyper-62.glb](../public/models/options/hyper-62.glb) | 509,372 | 73,996 | 继承整车动画 |
| [options/litening.glb](../public/models/options/litening.glb) | 1,073,080 | 168,002 | 继承整车动画 |
| [options/madone.glb](../public/models/options/madone.glb) | 982,900 | 149,124 | 继承整车动画 |
| [options/monza.glb](../public/models/options/monza.glb) | 1,302,752 | 209,380 | 继承整车动画 |
| [options/o2-vam.glb](../public/models/options/o2-vam.glb) | 1,145,676 | 179,588 | 继承整车动画 |
| [options/one-bar.glb](../public/models/options/one-bar.glb) | 564,496 | 82,764 | 继承整车动画 |
| [options/orca.glb](../public/models/options/orca.glb) | 871,624 | 134,440 | 继承整车动画 |
| [options/ostro-vam.glb](../public/models/options/ostro-vam.glb) | 1,359,560 | 202,062 | 继承整车动画 |
| [options/propel.glb](../public/models/options/propel.glb) | 989,952 | 155,232 | 继承整车动画 |
| [options/reacto.glb](../public/models/options/reacto.glb) | 1,043,428 | 162,674 | 继承整车动画 |
| [options/record.glb](../public/models/options/record.glb) | 1,740,680 | 215,726 | 继承整车动画 |
| [options/red.glb](../public/models/options/red.glb) | 1,908,184 | 237,332 | 继承整车动画 |
| [options/rival.glb](../public/models/options/rival.glb) | 1,809,248 | 230,556 | 继承整车动画 |
| [options/s5.glb](../public/models/options/s5.glb) | 1,070,824 | 172,870 | 继承整车动画 |
| [options/tcr.glb](../public/models/options/tcr.glb) | 898,088 | 138,224 | 继承整车动画 |
| [options/ultegra.glb](../public/models/options/ultegra.glb) | 1,808,508 | 227,340 | 继承整车动画 |
| [options/v4rs.glb](../public/models/options/v4rs.glb) | 969,696 | 149,058 | 继承整车动画 |

## 按套件切换的细节模型

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [variants/105-cassette.glb](../public/models/variants/105-cassette.glb) | 430,008 | 39,324 | L3_explode |
| [variants/105-crankset-bb.glb](../public/models/variants/105-crankset-bb.glb) | 400,072 | 46,280 | L3_explode |
| [variants/105-di2-cassette.glb](../public/models/variants/105-di2-cassette.glb) | 430,008 | 39,324 | L3_explode |
| [variants/105-di2-crankset-bb.glb](../public/models/variants/105-di2-crankset-bb.glb) | 400,072 | 46,280 | L3_explode |
| [variants/105-di2-front-derailleur.glb](../public/models/variants/105-di2-front-derailleur.glb) | 117,324 | 10,432 | L3_explode |
| [variants/105-di2-rear-derailleur.glb](../public/models/variants/105-di2-rear-derailleur.glb) | 311,484 | 32,356 | L3_explode、mech_shift |
| [variants/105-di2-shifter.glb](../public/models/variants/105-di2-shifter.glb) | 184,500 | 19,692 | L3_explode |
| [variants/105-front-derailleur.glb](../public/models/variants/105-front-derailleur.glb) | 133,220 | 12,128 | L3_explode |
| [variants/105-rear-derailleur.glb](../public/models/variants/105-rear-derailleur.glb) | 328,388 | 34,188 | L3_explode、mech_shift |
| [variants/105-shifter.glb](../public/models/variants/105-shifter.glb) | 197,504 | 21,004 | L3_explode |
| [variants/chorus-cassette.glb](../public/models/variants/chorus-cassette.glb) | 452,620 | 41,284 | L3_explode |
| [variants/chorus-crankset-bb.glb](../public/models/variants/chorus-crankset-bb.glb) | 460,592 | 50,776 | L3_explode |
| [variants/chorus-front-derailleur.glb](../public/models/variants/chorus-front-derailleur.glb) | 128,072 | 11,360 | L3_explode |
| [variants/chorus-rear-derailleur.glb](../public/models/variants/chorus-rear-derailleur.glb) | 313,000 | 32,060 | L3_explode、mech_shift |
| [variants/chorus-shifter.glb](../public/models/variants/chorus-shifter.glb) | 199,988 | 21,188 | L3_explode |
| [variants/force-cassette.glb](../public/models/variants/force-cassette.glb) | 390,516 | 35,832 | L3_explode |
| [variants/force-crankset-bb.glb](../public/models/variants/force-crankset-bb.glb) | 483,868 | 53,256 | L3_explode |
| [variants/force-front-derailleur.glb](../public/models/variants/force-front-derailleur.glb) | 132,004 | 11,376 | L3_explode |
| [variants/force-rear-derailleur.glb](../public/models/variants/force-rear-derailleur.glb) | 330,388 | 33,940 | L3_explode、mech_shift |
| [variants/force-shifter.glb](../public/models/variants/force-shifter.glb) | 185,760 | 19,848 | L3_explode |
| [variants/record-cassette.glb](../public/models/variants/record-cassette.glb) | 400,092 | 36,188 | L3_explode |
| [variants/record-crankset-bb.glb](../public/models/variants/record-crankset-bb.glb) | 435,336 | 47,198 | L3_explode |
| [variants/record-front-derailleur.glb](../public/models/variants/record-front-derailleur.glb) | 116,252 | 9,928 | L3_explode |
| [variants/record-rear-derailleur.glb](../public/models/variants/record-rear-derailleur.glb) | 311,216 | 31,720 | L3_explode、mech_shift |
| [variants/record-shifter.glb](../public/models/variants/record-shifter.glb) | 186,656 | 19,908 | L3_explode |
| [variants/red-cassette.glb](../public/models/variants/red-cassette.glb) | 398,640 | 35,788 | L3_explode |
| [variants/red-crankset-bb.glb](../public/models/variants/red-crankset-bb.glb) | 483,152 | 53,936 | L3_explode |
| [variants/red-front-derailleur.glb](../public/models/variants/red-front-derailleur.glb) | 132,708 | 11,376 | L3_explode |
| [variants/red-rear-derailleur.glb](../public/models/variants/red-rear-derailleur.glb) | 331,276 | 33,984 | L3_explode、mech_shift |
| [variants/red-shifter.glb](../public/models/variants/red-shifter.glb) | 185,792 | 19,848 | L3_explode |
| [variants/rival-cassette.glb](../public/models/variants/rival-cassette.glb) | 395,088 | 36,136 | L3_explode |
| [variants/rival-crankset-bb.glb](../public/models/variants/rival-crankset-bb.glb) | 449,152 | 53,296 | L3_explode |
| [variants/rival-front-derailleur.glb](../public/models/variants/rival-front-derailleur.glb) | 120,644 | 10,592 | L3_explode |
| [variants/rival-rear-derailleur.glb](../public/models/variants/rival-rear-derailleur.glb) | 293,668 | 30,100 | L3_explode、mech_shift |
| [variants/rival-shifter.glb](../public/models/variants/rival-shifter.glb) | 197,636 | 21,004 | L3_explode |
| [variants/ultegra-cassette.glb](../public/models/variants/ultegra-cassette.glb) | 438,020 | 39,844 | L3_explode |
| [variants/ultegra-crankset-bb.glb](../public/models/variants/ultegra-crankset-bb.glb) | 413,900 | 47,076 | L3_explode |
| [variants/ultegra-front-derailleur.glb](../public/models/variants/ultegra-front-derailleur.glb) | 117,324 | 10,432 | L3_explode |
| [variants/ultegra-rear-derailleur.glb](../public/models/variants/ultegra-rear-derailleur.glb) | 311,832 | 32,356 | L3_explode、mech_shift |
| [variants/ultegra-shifter.glb](../public/models/variants/ultegra-shifter.glb) | 185,248 | 19,692 | L3_explode |
