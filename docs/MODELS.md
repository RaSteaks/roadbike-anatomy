# 公路车模型清单

Blender 3.6.10 生成，Meshopt 压缩。共 76 个 GLB，41,813,992 字节，含各系列重复使用的 86 段动画。三角面包含文件里的互斥装配选项。

默认首次打开只加载 bike.glb。更换车架和传动时保留整车动画节点，只替换其下的网格。选中刹变手柄、前拨、后拨、牙盘或飞轮的细节时，按当前套件加载相应的细节文件。默认车架是 Specialized Tarmac SL8，默认套件为 Shimano DURA-ACE R9200 Di2。

## 整车与结构场景

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [bike.glb](../public/models/bike.glb) | 4,700,972 | 598,164 | L1_explode、L2_cockpit、L2_frameset、L2_groupset、L2_pedals、L2_saddle、L2_wheelset |
| [detail/caliper.glb](../public/models/detail/caliper.glb) | 190,320 | 18,116 | L3_explode、mech_brake |
| [detail/cassette.glb](../public/models/detail/cassette.glb) | 416,184 | 37,824 | L3_explode |
| [detail/chain.glb](../public/models/detail/chain.glb) | 116,792 | 13,384 | L3_explode |
| [detail/crankset-bb.glb](../public/models/detail/crankset-bb.glb) | 359,104 | 40,072 | L3_explode |
| [detail/front-derailleur.glb](../public/models/detail/front-derailleur.glb) | 111,312 | 9,568 | L3_explode |
| [detail/headset.glb](../public/models/detail/headset.glb) | 219,884 | 26,918 | L3_explode |
| [detail/hub-dt-ratchet.glb](../public/models/detail/hub-dt-ratchet.glb) | 1,017,924 | 112,174 | L3_explode、mech_drive、mech_coast |
| [detail/hub-enve.glb](../public/models/detail/hub-enve.glb) | 852,196 | 94,492 | L3_explode、mech_drive、mech_coast |
| [detail/hub-onyx.glb](../public/models/detail/hub-onyx.glb) | 185,128 | 15,504 | L3_explode、mech_drive、mech_coast |
| [detail/hub-pawl.glb](../public/models/detail/hub-pawl.glb) | 259,436 | 25,108 | L3_explode、mech_drive、mech_coast |
| [detail/hub-shimano.glb](../public/models/detail/hub-shimano.glb) | 492,536 | 61,848 | L3_explode、mech_drive、mech_coast |
| [detail/pedal-cleat.glb](../public/models/detail/pedal-cleat.glb) | 230,036 | 21,134 | L3_explode、mech_clip |
| [detail/rear-derailleur.glb](../public/models/detail/rear-derailleur.glb) | 259,168 | 26,188 | L3_explode、mech_shift |
| [detail/rim-brake.glb](../public/models/detail/rim-brake.glb) | 116,220 | 10,312 | L3_explode、mech_rim_brake |
| [detail/rim-section.glb](../public/models/detail/rim-section.glb) | 158,840 | 20,400 | L3_explode |
| [detail/saddle-layers.glb](../public/models/detail/saddle-layers.glb) | 750,180 | 56,044 | L3_explode |
| [detail/shifter.glb](../public/models/detail/shifter.glb) | 133,352 | 11,452 | L3_explode |

## 车架与套件替换网格

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [options/105-di2.glb](../public/models/options/105-di2.glb) | 1,299,880 | 157,080 | 继承整车动画 |
| [options/105.glb](../public/models/options/105.glb) | 1,335,544 | 161,288 | 继承整车动画 |
| [options/aeroad.glb](../public/models/options/aeroad.glb) | 967,056 | 155,152 | 继承整车动画 |
| [options/chorus.glb](../public/models/options/chorus.glb) | 1,387,808 | 163,604 | 继承整车动画 |
| [options/dogma.glb](../public/models/options/dogma.glb) | 1,139,072 | 146,532 | 继承整车动画 |
| [options/force.glb](../public/models/options/force.glb) | 1,426,700 | 168,556 | 继承整车动画 |
| [options/litening.glb](../public/models/options/litening.glb) | 1,040,020 | 164,026 | 继承整车动画 |
| [options/madone.glb](../public/models/options/madone.glb) | 949,688 | 145,098 | 继承整车动画 |
| [options/orca.glb](../public/models/options/orca.glb) | 838,180 | 130,432 | 继承整车动画 |
| [options/propel.glb](../public/models/options/propel.glb) | 956,632 | 151,250 | 继承整车动画 |
| [options/reacto.glb](../public/models/options/reacto.glb) | 1,010,092 | 158,634 | 继承整车动画 |
| [options/record.glb](../public/models/options/record.glb) | 1,297,288 | 152,250 | 继承整车动画 |
| [options/red.glb](../public/models/options/red.glb) | 1,428,348 | 169,280 | 继承整车动画 |
| [options/rival.glb](../public/models/options/rival.glb) | 1,363,004 | 166,888 | 继承整车动画 |
| [options/s5.glb](../public/models/options/s5.glb) | 1,037,140 | 168,892 | 继承整车动画 |
| [options/tcr.glb](../public/models/options/tcr.glb) | 863,884 | 134,172 | 继承整车动画 |
| [options/ultegra.glb](../public/models/options/ultegra.glb) | 1,337,296 | 160,592 | 继承整车动画 |
| [options/v4rs.glb](../public/models/options/v4rs.glb) | 937,560 | 145,140 | 继承整车动画 |

## 按套件切换的细节模型

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [variants/105-cassette.glb](../public/models/variants/105-cassette.glb) | 424,240 | 38,588 | L3_explode |
| [variants/105-crankset-bb.glb](../public/models/variants/105-crankset-bb.glb) | 347,504 | 40,072 | L3_explode |
| [variants/105-di2-cassette.glb](../public/models/variants/105-di2-cassette.glb) | 424,240 | 38,588 | L3_explode |
| [variants/105-di2-crankset-bb.glb](../public/models/variants/105-di2-crankset-bb.glb) | 347,504 | 40,072 | L3_explode |
| [variants/105-di2-front-derailleur.glb](../public/models/variants/105-di2-front-derailleur.glb) | 110,088 | 9,568 | L3_explode |
| [variants/105-di2-rear-derailleur.glb](../public/models/variants/105-di2-rear-derailleur.glb) | 264,656 | 26,548 | L3_explode、mech_shift |
| [variants/105-di2-shifter.glb](../public/models/variants/105-di2-shifter.glb) | 132,580 | 11,452 | L3_explode |
| [variants/105-front-derailleur.glb](../public/models/variants/105-front-derailleur.glb) | 125,556 | 11,264 | L3_explode |
| [variants/105-rear-derailleur.glb](../public/models/variants/105-rear-derailleur.glb) | 277,944 | 27,948 | L3_explode、mech_shift |
| [variants/105-shifter.glb](../public/models/variants/105-shifter.glb) | 142,304 | 12,472 | L3_explode |
| [variants/chorus-cassette.glb](../public/models/variants/chorus-cassette.glb) | 446,912 | 40,548 | L3_explode |
| [variants/chorus-crankset-bb.glb](../public/models/variants/chorus-crankset-bb.glb) | 410,472 | 44,856 | L3_explode |
| [variants/chorus-front-derailleur.glb](../public/models/variants/chorus-front-derailleur.glb) | 122,912 | 10,784 | L3_explode |
| [variants/chorus-rear-derailleur.glb](../public/models/variants/chorus-rear-derailleur.glb) | 274,304 | 27,164 | L3_explode、mech_shift |
| [variants/chorus-shifter.glb](../public/models/variants/chorus-shifter.glb) | 144,980 | 12,656 | L3_explode |
| [variants/force-cassette.glb](../public/models/variants/force-cassette.glb) | 391,028 | 35,960 | L3_explode |
| [variants/force-crankset-bb.glb](../public/models/variants/force-crankset-bb.glb) | 429,296 | 46,760 | L3_explode |
| [variants/force-front-derailleur.glb](../public/models/variants/force-front-derailleur.glb) | 126,836 | 10,800 | L3_explode |
| [variants/force-rear-derailleur.glb](../public/models/variants/force-rear-derailleur.glb) | 281,464 | 27,940 | L3_explode、mech_shift |
| [variants/force-shifter.glb](../public/models/variants/force-shifter.glb) | 132,836 | 11,532 | L3_explode |
| [variants/record-cassette.glb](../public/models/variants/record-cassette.glb) | 394,260 | 35,452 | L3_explode |
| [variants/record-crankset-bb.glb](../public/models/variants/record-crankset-bb.glb) | 385,180 | 41,278 | L3_explode |
| [variants/record-front-derailleur.glb](../public/models/variants/record-front-derailleur.glb) | 112,360 | 9,496 | L3_explode |
| [variants/record-rear-derailleur.glb](../public/models/variants/record-rear-derailleur.glb) | 273,424 | 26,968 | L3_explode、mech_shift |
| [variants/record-shifter.glb](../public/models/variants/record-shifter.glb) | 133,768 | 11,592 | L3_explode |
| [variants/red-cassette.glb](../public/models/variants/red-cassette.glb) | 399,152 | 35,916 | L3_explode |
| [variants/red-crankset-bb.glb](../public/models/variants/red-crankset-bb.glb) | 428,292 | 47,440 | L3_explode |
| [variants/red-front-derailleur.glb](../public/models/variants/red-front-derailleur.glb) | 127,544 | 10,800 | L3_explode |
| [variants/red-rear-derailleur.glb](../public/models/variants/red-rear-derailleur.glb) | 282,380 | 27,984 | L3_explode、mech_shift |
| [variants/red-shifter.glb](../public/models/variants/red-shifter.glb) | 132,836 | 11,532 | L3_explode |
| [variants/rival-cassette.glb](../public/models/variants/rival-cassette.glb) | 389,320 | 35,400 | L3_explode |
| [variants/rival-crankset-bb.glb](../public/models/variants/rival-crankset-bb.glb) | 398,628 | 47,376 | L3_explode |
| [variants/rival-front-derailleur.glb](../public/models/variants/rival-front-derailleur.glb) | 114,264 | 9,872 | L3_explode |
| [variants/rival-rear-derailleur.glb](../public/models/variants/rival-rear-derailleur.glb) | 255,040 | 25,252 | L3_explode、mech_shift |
| [variants/rival-shifter.glb](../public/models/variants/rival-shifter.glb) | 143,488 | 12,472 | L3_explode |
| [variants/ultegra-cassette.glb](../public/models/variants/ultegra-cassette.glb) | 432,252 | 39,108 | L3_explode |
| [variants/ultegra-crankset-bb.glb](../public/models/variants/ultegra-crankset-bb.glb) | 361,404 | 40,868 | L3_explode |
| [variants/ultegra-front-derailleur.glb](../public/models/variants/ultegra-front-derailleur.glb) | 110,068 | 9,568 | L3_explode |
| [variants/ultegra-rear-derailleur.glb](../public/models/variants/ultegra-rear-derailleur.glb) | 264,792 | 26,548 | L3_explode、mech_shift |
| [variants/ultegra-shifter.glb](../public/models/variants/ultegra-shifter.glb) | 133,108 | 11,452 | L3_explode |
