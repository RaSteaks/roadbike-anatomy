# 公路车模型清单

Blender 3.6.10 生成，Meshopt 压缩。共 101 个 GLB，64,451,992 字节，含各系列重复使用的 87 段动画。三角面包含文件里的互斥装配选项。仅整车在网页压缩前简化三角面并锁定网格边界，车架字标、码表标志等印刷文字不参与简化。独立细节和替换件保留原始拓扑。

默认首次打开只加载 bike.glb。整车自带 Shimano FREEZA 碟片，换成其他碟片时只加载对应的 options/rotor-*.glb。detail/rotor.glb 收录六种碟片，detail/chain.glb 收录六种链条，每次只显示一种。更换车架和传动时保留整车动画节点，只替换其下的网格。选中刹变手柄、前拨、后拨、牙盘或飞轮的细节时，按当前套件加载相应的细节文件。默认车架是 Specialized Tarmac SL8，默认套件为 Shimano DURA-ACE R9200 Di2。

## 整车与结构场景

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [bike.glb](../public/models/bike.glb) | 4,759,744 | 598,510 | L1_explode、L2_cockpit、L2_frameset、L2_groupset、L2_pedals、L2_saddle、L2_wheelset |
| [detail/caliper.glb](../public/models/detail/caliper.glb) | 197,104 | 21,644 | L3_explode、mech_brake |
| [detail/cassette.glb](../public/models/detail/cassette.glb) | 406,624 | 38,560 | L3_explode |
| [detail/chain.glb](../public/models/detail/chain.glb) | 585,728 | 93,920 | L3_explode |
| [detail/crankset-bb.glb](../public/models/detail/crankset-bb.glb) | 397,356 | 47,320 | L3_explode |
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
| [detail/shifter.glb](../public/models/detail/shifter.glb) | 176,768 | 20,624 | L3_explode |

## 车架、套件、把组、轮组与碟片替换网格

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [options/105-di2.glb](../public/models/options/105-di2.glb) | 1,594,676 | 215,580 | 继承整车动画 |
| [options/105.glb](../public/models/options/105.glb) | 1,633,772 | 220,420 | 继承整车动画 |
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
| [options/chorus.glb](../public/models/options/chorus.glb) | 1,664,352 | 221,460 | 继承整车动画 |
| [options/dogma.glb](../public/models/options/dogma.glb) | 1,141,424 | 146,510 | 继承整车动画 |
| [options/factor-one.glb](../public/models/options/factor-one.glb) | 1,366,400 | 213,117 | 继承整车动画 |
| [options/force.glb](../public/models/options/force.glb) | 1,741,992 | 230,928 | 继承整车动画 |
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
| [options/record.glb](../public/models/options/record.glb) | 1,576,320 | 208,842 | 继承整车动画 |
| [options/red.glb](../public/models/options/red.glb) | 1,742,748 | 231,700 | 继承整车动画 |
| [options/road-logic.glb](../public/models/options/road-logic.glb) | 1,346,536 | 201,361 | 继承整车动画 |
| [options/rotor-campagnolo.glb](../public/models/options/rotor-campagnolo.glb) | 88,952 | 11,828 | 继承整车动画 |
| [options/rotor-centerline.glb](../public/models/options/rotor-centerline.glb) | 110,260 | 15,568 | 继承整车动画 |
| [options/rotor-floating.glb](../public/models/options/rotor-floating.glb) | 172,180 | 22,760 | 继承整车动画 |
| [options/rotor-paceline.glb](../public/models/options/rotor-paceline.glb) | 100,380 | 13,514 | 继承整车动画 |
| [options/rotor-wave.glb](../public/models/options/rotor-wave.glb) | 168,616 | 23,808 | 继承整车动画 |
| [options/rival.glb](../public/models/options/rival.glb) | 1,642,916 | 224,820 | 继承整车动画 |
| [options/s5.glb](../public/models/options/s5.glb) | 1,097,696 | 167,586 | 继承整车动画 |
| [options/sl5.glb](../public/models/options/sl5.glb) | 1,428,948 | 225,577 | 继承整车动画 |
| [options/tcr.glb](../public/models/options/tcr.glb) | 885,040 | 133,429 | 继承整车动画 |
| [options/ultegra.glb](../public/models/options/ultegra.glb) | 1,636,992 | 219,668 | 继承整车动画 |
| [options/v4rs.glb](../public/models/options/v4rs.glb) | 969,640 | 144,434 | 继承整车动画 |

## 按套件切换的细节模型

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [variants/105-cassette.glb](../public/models/variants/105-cassette.glb) | 414,948 | 39,324 | L3_explode |
| [variants/105-crankset-bb.glb](../public/models/variants/105-crankset-bb.glb) | 384,984 | 47,320 | L3_explode |
| [variants/105-di2-cassette.glb](../public/models/variants/105-di2-cassette.glb) | 414,948 | 39,324 | L3_explode |
| [variants/105-di2-crankset-bb.glb](../public/models/variants/105-di2-crankset-bb.glb) | 384,984 | 47,320 | L3_explode |
| [variants/105-di2-front-derailleur.glb](../public/models/variants/105-di2-front-derailleur.glb) | 109,668 | 10,880 | L3_explode |
| [variants/105-di2-rear-derailleur.glb](../public/models/variants/105-di2-rear-derailleur.glb) | 292,700 | 34,884 | L3_explode、mech_shift |
| [variants/105-di2-shifter.glb](../public/models/variants/105-di2-shifter.glb) | 176,376 | 20,624 | L3_explode |
| [variants/105-front-derailleur.glb](../public/models/variants/105-front-derailleur.glb) | 125,488 | 12,672 | L3_explode |
| [variants/105-rear-derailleur.glb](../public/models/variants/105-rear-derailleur.glb) | 307,188 | 36,652 | L3_explode、mech_shift |
| [variants/105-shifter.glb](../public/models/variants/105-shifter.glb) | 188,876 | 21,872 | L3_explode |
| [variants/chorus-cassette.glb](../public/models/variants/chorus-cassette.glb) | 435,700 | 41,540 | L3_explode |
| [variants/chorus-crankset-bb.glb](../public/models/variants/chorus-crankset-bb.glb) | 441,012 | 52,184 | L3_explode |
| [variants/chorus-front-derailleur.glb](../public/models/variants/chorus-front-derailleur.glb) | 122,084 | 11,840 | L3_explode |
| [variants/chorus-rear-derailleur.glb](../public/models/variants/chorus-rear-derailleur.glb) | 294,736 | 34,656 | L3_explode、mech_shift |
| [variants/chorus-shifter.glb](../public/models/variants/chorus-shifter.glb) | 191,456 | 22,120 | L3_explode |
| [variants/force-cassette.glb](../public/models/variants/force-cassette.glb) | 377,588 | 35,832 | L3_explode |
| [variants/force-crankset-bb.glb](../public/models/variants/force-crankset-bb.glb) | 474,448 | 56,156 | L3_explode |
| [variants/force-front-derailleur.glb](../public/models/variants/force-front-derailleur.glb) | 125,760 | 11,952 | L3_explode |
| [variants/force-rear-derailleur.glb](../public/models/variants/force-rear-derailleur.glb) | 309,468 | 36,328 | L3_explode、mech_shift |
| [variants/force-shifter.glb](../public/models/variants/force-shifter.glb) | 177,488 | 20,844 | L3_explode |
| [variants/record-cassette.glb](../public/models/variants/record-cassette.glb) | 384,228 | 36,188 | L3_explode |
| [variants/record-crankset-bb.glb](../public/models/variants/record-crankset-bb.glb) | 416,228 | 48,222 | L3_explode |
| [variants/record-front-derailleur.glb](../public/models/variants/record-front-derailleur.glb) | 110,828 | 10,440 | L3_explode |
| [variants/record-rear-derailleur.glb](../public/models/variants/record-rear-derailleur.glb) | 294,392 | 34,316 | L3_explode、mech_shift |
| [variants/record-shifter.glb](../public/models/variants/record-shifter.glb) | 178,944 | 20,968 | L3_explode |
| [variants/red-cassette.glb](../public/models/variants/red-cassette.glb) | 384,760 | 35,788 | L3_explode |
| [variants/red-crankset-bb.glb](../public/models/variants/red-crankset-bb.glb) | 473,600 | 56,884 | L3_explode |
| [variants/red-front-derailleur.glb](../public/models/variants/red-front-derailleur.glb) | 126,404 | 11,952 | L3_explode |
| [variants/red-rear-derailleur.glb](../public/models/variants/red-rear-derailleur.glb) | 310,676 | 36,372 | L3_explode、mech_shift |
| [variants/red-shifter.glb](../public/models/variants/red-shifter.glb) | 177,544 | 20,844 | L3_explode |
| [variants/rival-cassette.glb](../public/models/variants/rival-cassette.glb) | 382,200 | 36,136 | L3_explode |
| [variants/rival-crankset-bb.glb](../public/models/variants/rival-crankset-bb.glb) | 436,304 | 55,696 | L3_explode |
| [variants/rival-front-derailleur.glb](../public/models/variants/rival-front-derailleur.glb) | 114,156 | 11,072 | L3_explode |
| [variants/rival-rear-derailleur.glb](../public/models/variants/rival-rear-derailleur.glb) | 274,884 | 32,244 | L3_explode、mech_shift |
| [variants/rival-shifter.glb](../public/models/variants/rival-shifter.glb) | 189,156 | 21,872 | L3_explode |
| [variants/ultegra-cassette.glb](../public/models/variants/ultegra-cassette.glb) | 421,724 | 39,844 | L3_explode |
| [variants/ultegra-crankset-bb.glb](../public/models/variants/ultegra-crankset-bb.glb) | 399,760 | 48,116 | L3_explode |
| [variants/ultegra-front-derailleur.glb](../public/models/variants/ultegra-front-derailleur.glb) | 109,700 | 10,880 | L3_explode |
| [variants/ultegra-rear-derailleur.glb](../public/models/variants/ultegra-rear-derailleur.glb) | 293,056 | 34,884 | L3_explode、mech_shift |
| [variants/ultegra-shifter.glb](../public/models/variants/ultegra-shifter.glb) | 176,948 | 20,624 | L3_explode |
