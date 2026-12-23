# 公路车模型清单

Blender 3.6.10 生成，Meshopt 压缩。共 208 个 GLB，222,835,404 字节，含各系列重复使用的 121 段动画。三角面包含文件里的互斥装配选项。整车在导出时保留完整的碟片倒角与开孔、握套曲面和链条滚子。压缩时不做减面，保留建模网格。网格压缩后仍会剔除量化产生的退化面。

默认首次打开只加载 bike.glb。整车自带 Shimano FREEZA 碟片，换成其他碟片时只加载对应的 options/rotor-*.glb。detail/caliper.glb 展示液压卡钳，detail/cable-caliper.glb 展示线拉卡钳。两种碟刹共用轮端安装座与碟片，分别使用油管与钢索。detail/rotor.glb 收录六种碟片，detail/chain.glb 收录六种链条，每次只显示一种。更换车架和传动时保留整车动画节点，只替换其下的网格。选中刹变手柄、前拨、后拨、牙盘或飞轮的细节时，按当前套件加载相应的细节文件。默认车架是 Specialized Tarmac SL8，默认套件为 Shimano DURA-ACE R9200 Di2。

九套传动系统共用同一套加载规则。整车中的后拨按链条张力定位，单独查看时显示离车回位姿态。前拨和后拨各有一个细节文件，牙盘、左右曲柄与中轴收在同一个 `crankset-bb` 文件中。默认套件使用 `detail/`，其余八套使用 `variants/<套件 ID>-<零件>.glb`。

圈刹整车使用 `options/<车架 ID>.glb` 中的开口勾爪、快拆、前后夹器和走线，搭配 `variants/qr-<套件 ID>.glb` 中按后开档 130 mm 重新布置的传动，以及四套专门的圈刹轮组。前后夹器共用局部网格时按一个网格统计三角面。九种夹器、四种快拆后花鼓和拉线剖面可单独拆解。选件、实物照片和规格见[圈刹建模依据](REFERENCES.md#圈刹公路车架)。

## 三角面与文件大小

模型不设三角面上限。[校验脚本](../scripts/validate-content.mjs) 统计面数与文件大小，检查零面积三角形，并要求搭配器中的车架、套件、把组、轮组和碟片替换文件小于 2,000,000 字节。这个限制不适用于独立细节文件。整车包含互斥选项，屏幕实际绘制的面数随选件和视角变化。

## 整车与结构场景

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [bike.glb](../public/models/bike.glb) | 7,413,656 | 1,042,235 | L1_explode、L2_cockpit、L2_frameset、L2_groupset、L2_pedals、L2_saddle、L2_wheelset |
| [detail/brake-cable.glb](../public/models/detail/brake-cable.glb) | 618,844 | 79,888 | L3_explode |
| [detail/cable-caliper.glb](../public/models/detail/cable-caliper.glb) | 202,704 | 19,572 | L3_explode、mech_cable_disc |
| [detail/caliper.glb](../public/models/detail/caliper.glb) | 206,432 | 22,828 | L3_explode、mech_brake |
| [detail/cassette.glb](../public/models/detail/cassette.glb) | 406,624 | 38,560 | L3_explode |
| [detail/chain.glb](../public/models/detail/chain.glb) | 585,728 | 93,920 | L3_explode |
| [detail/crankset-bb.glb](../public/models/detail/crankset-bb.glb) | 5,401,128 | 953,374 | L3_explode |
| [detail/front-derailleur.glb](../public/models/detail/front-derailleur.glb) | 640,708 | 95,824 | L3_explode |
| [detail/headset.glb](../public/models/detail/headset.glb) | 201,700 | 26,214 | L3_explode |
| [detail/hub-dt-ratchet.glb](../public/models/detail/hub-dt-ratchet.glb) | 903,680 | 109,798 | L3_explode、mech_coast、mech_drive |
| [detail/hub-enve.glb](../public/models/detail/hub-enve.glb) | 761,872 | 92,340 | L3_explode、mech_coast、mech_drive |
| [detail/hub-onyx.glb](../public/models/detail/hub-onyx.glb) | 170,172 | 16,680 | L3_explode、mech_coast、mech_drive |
| [detail/hub-pawl.glb](../public/models/detail/hub-pawl.glb) | 257,040 | 29,076 | L3_explode、mech_coast、mech_drive |
| [detail/hub-shimano.glb](../public/models/detail/hub-shimano.glb) | 437,148 | 59,720 | L3_explode、mech_coast、mech_drive |
| [detail/pedal-cleat.glb](../public/models/detail/pedal-cleat.glb) | 299,040 | 31,300 | L3_explode、mech_clip |
| [detail/quick-release.glb](../public/models/detail/quick-release.glb) | 332,964 | 39,424 | L3_explode、mech_qr |
| [detail/rear-derailleur.glb](../public/models/detail/rear-derailleur.glb) | 1,247,168 | 196,001 | L3_explode、mech_shift |
| [detail/rim-brake.glb](../public/models/detail/rim-brake.glb) | 292,804 | 34,160 | L3_explode、mech_rim_brake |
| [detail/rim-section.glb](../public/models/detail/rim-section.glb) | 244,368 | 31,784 | L3_explode |
| [detail/rotor.glb](../public/models/detail/rotor.glb) | 1,889,824 | 290,038 | L3_explode |
| [detail/saddle-layers.glb](../public/models/detail/saddle-layers.glb) | 868,332 | 68,868 | L3_explode |
| [detail/shifter.glb](../public/models/detail/shifter.glb) | 238,196 | 30,180 | L3_explode |
| [detail/valves.glb](../public/models/detail/valves.glb) | 850,240 | 133,736 | L3_explode |

## 车架、套件、把组、轮组与碟片替换网格

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [options/105-di2.glb](../public/models/options/105-di2.glb) | 1,885,984 | 255,968 | 继承整车动画 |
| [options/105.glb](../public/models/options/105.glb) | 1,862,528 | 250,926 | 继承整车动画 |
| [options/ab02.glb](../public/models/options/ab02.glb) | 684,616 | 103,343 | 继承整车动画 |
| [options/ab03.glb](../public/models/options/ab03.glb) | 756,360 | 113,433 | 继承整车动画 |
| [options/addict-10.glb](../public/models/options/addict-10.glb) | 906,592 | 136,898 | 继承整车动画 |
| [options/addict-rc.glb](../public/models/options/addict-rc.glb) | 882,720 | 138,822 | 继承整车动画 |
| [options/aeroad.glb](../public/models/options/aeroad.glb) | 1,012,992 | 154,773 | 继承整车动画 |
| [options/aethos-2.glb](../public/models/options/aethos-2.glb) | 880,068 | 130,456 | 继承整车动画 |
| [options/agile.glb](../public/models/options/agile.glb) | 909,992 | 137,301 | 继承整车动画 |
| [options/allez-sport.glb](../public/models/options/allez-sport.glb) | 870,176 | 129,965 | 继承整车动画 |
| [options/allez-sprint.glb](../public/models/options/allez-sprint.glb) | 919,432 | 139,790 | 继承整车动画 |
| [options/avant.glb](../public/models/options/avant.glb) | 884,876 | 133,295 | 继承整车动画 |
| [options/black-2833.glb](../public/models/options/black-2833.glb) | 468,100 | 71,540 | 继承整车动画 |
| [options/black-45.glb](../public/models/options/black-45.glb) | 457,852 | 71,540 | 继承整车动画 |
| [options/black-4858.glb](../public/models/options/black-4858.glb) | 448,312 | 70,660 | 继承整车动画 |
| [options/black-62.glb](../public/models/options/black-62.glb) | 448,068 | 71,356 | 继承整车动画 |
| [options/black-five.glb](../public/models/options/black-five.glb) | 451,820 | 85,280 | 继承整车动画 |
| [options/black-integrated.glb](../public/models/options/black-integrated.glb) | 688,244 | 104,069 | 继承整车动画 |
| [options/black-road.glb](../public/models/options/black-road.glb) | 444,136 | 58,046 | 继承整车动画 |
| [options/bora-wto.glb](../public/models/options/bora-wto.glb) | 733,188 | 109,300 | 继承整车动画 |
| [options/c5-aero.glb](../public/models/options/c5-aero.glb) | 945,728 | 144,339 | 继承整车动画 |
| [options/c64.glb](../public/models/options/c64.glb) | 1,888,008 | 278,662 | 继承整车动画 |
| [options/c68-allroad.glb](../public/models/options/c68-allroad.glb) | 956,988 | 141,920 | 继承整车动画 |
| [options/c68-road.glb](../public/models/options/c68-road.glb) | 969,212 | 143,726 | 继承整车动画 |
| [options/c72-road.glb](../public/models/options/c72-road.glb) | 985,512 | 146,272 | 继承整车动画 |
| [options/caad12.glb](../public/models/options/caad12.glb) | 1,784,700 | 259,863 | 继承整车动画 |
| [options/caad14.glb](../public/models/options/caad14.glb) | 883,608 | 131,736 | 继承整车动画 |
| [options/caledonia-5.glb](../public/models/options/caledonia-5.glb) | 938,924 | 140,203 | 继承整车动画 |
| [options/chorus.glb](../public/models/options/chorus.glb) | 1,913,484 | 255,541 | 继承整车动画 |
| [options/contend-ar.glb](../public/models/options/contend-ar.glb) | 877,464 | 132,133 | 继承整车动画 |
| [options/contend-sl-disc.glb](../public/models/options/contend-sl-disc.glb) | 881,556 | 133,385 | 继承整车动画 |
| [options/defy-advanced-sl.glb](../public/models/options/defy-advanced-sl.glb) | 865,492 | 131,473 | 继承整车动画 |
| [options/dogma-f10.glb](../public/models/options/dogma-f10.glb) | 1,856,160 | 277,402 | 继承整车动画 |
| [options/dogma-x.glb](../public/models/options/dogma-x.glb) | 1,149,240 | 143,881 | 继承整车动画 |
| [options/dogma.glb](../public/models/options/dogma.glb) | 1,140,448 | 146,384 | 继承整车动画 |
| [options/domane-al-gen-4.glb](../public/models/options/domane-al-gen-4.glb) | 884,752 | 132,080 | 继承整车动画 |
| [options/domane-slr-gen-4.glb](../public/models/options/domane-slr-gen-4.glb) | 932,436 | 141,731 | 继承整车动画 |
| [options/emonda-alr-disc.glb](../public/models/options/emonda-alr-disc.glb) | 855,136 | 134,275 | 继承整车动画 |
| [options/emonda-slr-rim.glb](../public/models/options/emonda-slr-rim.glb) | 1,809,084 | 263,944 | 继承整车动画 |
| [options/endurace-allroad.glb](../public/models/options/endurace-allroad.glb) | 869,276 | 131,348 | 继承整车动画 |
| [options/endurace-cf.glb](../public/models/options/endurace-cf.glb) | 855,348 | 134,080 | 继承整车动画 |
| [options/endurace-cfr.glb](../public/models/options/endurace-cfr.glb) | 926,472 | 147,086 | 继承整车动画 |
| [options/f7.glb](../public/models/options/f7.glb) | 1,142,056 | 146,634 | 继承整车动画 |
| [options/factor-one.glb](../public/models/options/factor-one.glb) | 1,369,720 | 213,263 | 继承整车动画 |
| [options/filante-sl.glb](../public/models/options/filante-sl.glb) | 960,804 | 151,089 | 继承整车动画 |
| [options/filante-slr-id2.glb](../public/models/options/filante-slr-id2.glb) | 1,061,972 | 160,596 | 继承整车动画 |
| [options/filante-slr.glb](../public/models/options/filante-slr.glb) | 966,644 | 152,285 | 继承整车动画 |
| [options/filante-ultimate.glb](../public/models/options/filante-ultimate.glb) | 1,070,240 | 162,464 | 继承整车动画 |
| [options/foil-rc-rim.glb](../public/models/options/foil-rc-rim.glb) | 1,773,096 | 268,755 | 继承整车动画 |
| [options/foil-rc.glb](../public/models/options/foil-rc.glb) | 1,031,992 | 157,291 | 继承整车动画 |
| [options/force.glb](../public/models/options/force.glb) | 1,993,908 | 264,893 | 继承整车动画 |
| [options/garda.glb](../public/models/options/garda.glb) | 992,544 | 145,180 | 继承整车动画 |
| [options/granturismo-sl.glb](../public/models/options/granturismo-sl.glb) | 924,508 | 138,363 | 继承整车动画 |
| [options/granturismo-slr.glb](../public/models/options/granturismo-slr.glb) | 925,824 | 139,124 | 继承整车动画 |
| [options/hb04.glb](../public/models/options/hb04.glb) | 708,468 | 101,748 | 继承整车动画 |
| [options/hyper-62.glb](../public/models/options/hyper-62.glb) | 443,820 | 69,212 | 继承整车动画 |
| [options/infinito.glb](../public/models/options/infinito.glb) | 923,800 | 138,132 | 继承整车动画 |
| [options/krypton-pro.glb](../public/models/options/krypton-pro.glb) | 964,072 | 145,189 | 继承整车动画 |
| [options/krypton.glb](../public/models/options/krypton.glb) | 959,088 | 145,107 | 继承整车动画 |
| [options/litening-air.glb](../public/models/options/litening-air.glb) | 926,828 | 142,156 | 继承整车动画 |
| [options/litening.glb](../public/models/options/litening.glb) | 1,082,112 | 163,477 | 继承整车动画 |
| [options/madone.glb](../public/models/options/madone.glb) | 945,908 | 141,013 | 继承整车动画 |
| [options/monza.glb](../public/models/options/monza.glb) | 1,341,428 | 206,080 | 继承整车动画 |
| [options/nitrogen-pro.glb](../public/models/options/nitrogen-pro.glb) | 1,034,112 | 158,395 | 继承整车动画 |
| [options/nitrogen.glb](../public/models/options/nitrogen.glb) | 1,034,512 | 157,312 | 继承整车动画 |
| [options/o2-vam.glb](../public/models/options/o2-vam.glb) | 1,177,780 | 175,870 | 继承整车动画 |
| [options/oltre-rc.glb](../public/models/options/oltre-rc.glb) | 1,115,076 | 168,970 | 继承整车动画 |
| [options/one-bar.glb](../public/models/options/one-bar.glb) | 767,940 | 109,435 | 继承整车动画 |
| [options/orca-aero.glb](../public/models/options/orca-aero.glb) | 1,073,696 | 162,151 | 继承整车动画 |
| [options/orca.glb](../public/models/options/orca.glb) | 865,940 | 129,201 | 继承整车动画 |
| [options/ostro-vam.glb](../public/models/options/ostro-vam.glb) | 1,375,748 | 198,043 | 继承整车动画 |
| [options/pr-oxic.glb](../public/models/options/pr-oxic.glb) | 788,416 | 130,664 | 继承整车动画 |
| [options/propel.glb](../public/models/options/propel.glb) | 949,524 | 151,159 | 继承整车动画 |
| [options/r5.glb](../public/models/options/r5.glb) | 883,612 | 132,071 | 继承整车动画 |
| [options/reacto.glb](../public/models/options/reacto.glb) | 1,035,976 | 154,761 | 继承整车动画 |
| [options/record.glb](../public/models/options/record.glb) | 1,835,000 | 245,216 | 继承整车动画 |
| [options/red.glb](../public/models/options/red.glb) | 1,998,540 | 266,288 | 继承整车动画 |
| [options/rival.glb](../public/models/options/rival.glb) | 1,885,356 | 258,676 | 继承整车动画 |
| [options/road-logic.glb](../public/models/options/road-logic.glb) | 1,679,768 | 244,219 | 继承整车动画 |
| [options/roadmachine.glb](../public/models/options/roadmachine.glb) | 933,620 | 141,667 | 继承整车动画 |
| [options/rotor-campagnolo.glb](../public/models/options/rotor-campagnolo.glb) | 530,556 | 83,510 | 继承整车动画 |
| [options/rotor-centerline.glb](../public/models/options/rotor-centerline.glb) | 296,156 | 47,080 | 继承整车动画 |
| [options/rotor-floating.glb](../public/models/options/rotor-floating.glb) | 769,736 | 117,906 | 继承整车动画 |
| [options/rotor-paceline.glb](../public/models/options/rotor-paceline.glb) | 618,028 | 94,536 | 继承整车动画 |
| [options/rotor-wave.glb](../public/models/options/rotor-wave.glb) | 602,700 | 92,364 | 继承整车动画 |
| [options/roubaix-sl8.glb](../public/models/options/roubaix-sl8.glb) | 955,760 | 141,749 | 继承整车动画 |
| [options/rs500.glb](../public/models/options/rs500.glb) | 704,064 | 120,760 | 继承整车动画 |
| [options/s5.glb](../public/models/options/s5.glb) | 1,118,624 | 171,190 | 继承整车动画 |
| [options/scultura-endurance.glb](../public/models/options/scultura-endurance.glb) | 889,036 | 133,189 | 继承整车动画 |
| [options/scultura-team.glb](../public/models/options/scultura-team.glb) | 891,104 | 134,929 | 继承整车动画 |
| [options/sl5.glb](../public/models/options/sl5.glb) | 1,817,492 | 272,973 | 继承整车动画 |
| [options/sl6.glb](../public/models/options/sl6.glb) | 1,849,836 | 270,460 | 继承整车动画 |
| [options/sl9.glb](../public/models/options/sl9.glb) | 1,018,548 | 154,542 | 继承整车动画 |
| [options/slc3-0.glb](../public/models/options/slc3-0.glb) | 871,552 | 130,203 | 继承整车动画 |
| [options/slc5-0.glb](../public/models/options/slc5-0.glb) | 924,632 | 138,699 | 继承整车动画 |
| [options/soloist.glb](../public/models/options/soloist.glb) | 975,700 | 147,960 | 继承整车动画 |
| [options/specialissima-rc.glb](../public/models/options/specialissima-rc.glb) | 934,844 | 140,946 | 继承整车动画 |
| [options/specialissima-rim.glb](../public/models/options/specialissima-rim.glb) | 1,756,372 | 260,747 | 继承整车动画 |
| [options/speedster-10.glb](../public/models/options/speedster-10.glb) | 890,108 | 133,578 | 继承整车动画 |
| [options/steelnovo.glb](../public/models/options/steelnovo.glb) | 841,552 | 124,734 | 继承整车动画 |
| [options/sum-pro.glb](../public/models/options/sum-pro.glb) | 960,564 | 144,491 | 继承整车动画 |
| [options/sum.glb](../public/models/options/sum.glb) | 937,676 | 143,190 | 继承整车动画 |
| [options/supersix-evo-gen-5.glb](../public/models/options/supersix-evo-gen-5.glb) | 943,732 | 142,070 | 继承整车动画 |
| [options/synapse-carbon.glb](../public/models/options/synapse-carbon.glb) | 932,200 | 141,116 | 继承整车动画 |
| [options/t1550-gen-2.glb](../public/models/options/t1550-gen-2.glb) | 1,047,212 | 157,945 | 继承整车动画 |
| [options/t1600-ultra.glb](../public/models/options/t1600-ultra.glb) | 1,029,004 | 156,056 | 继承整车动画 |
| [options/t1600.glb](../public/models/options/t1600.glb) | 1,003,164 | 155,119 | 继承整车动画 |
| [options/tcr-sl-rim.glb](../public/models/options/tcr-sl-rim.glb) | 1,828,688 | 276,174 | 继承整车动画 |
| [options/tcr.glb](../public/models/options/tcr.glb) | 886,424 | 133,529 | 继承整车动画 |
| [options/teammachine-r.glb](../public/models/options/teammachine-r.glb) | 994,644 | 152,000 | 继承整车动画 |
| [options/teammachine-rim.glb](../public/models/options/teammachine-rim.glb) | 1,854,752 | 270,743 | 继承整车动画 |
| [options/teammachine-slr.glb](../public/models/options/teammachine-slr.glb) | 918,552 | 140,394 | 继承整车动画 |
| [options/type-136.glb](../public/models/options/type-136.glb) | 1,091,128 | 169,790 | 继承整车动画 |
| [options/ultegra.glb](../public/models/options/ultegra.glb) | 1,932,244 | 262,324 | 继承整车动画 |
| [options/ultimate-cfr.glb](../public/models/options/ultimate-cfr.glb) | 858,776 | 134,702 | 继承整车动画 |
| [options/ultimate-slx-rim.glb](../public/models/options/ultimate-slx-rim.glb) | 1,837,036 | 267,029 | 继承整车动画 |
| [options/v4.glb](../public/models/options/v4.glb) | 973,032 | 145,584 | 继承整车动画 |
| [options/v4rs.glb](../public/models/options/v4rs.glb) | 970,548 | 144,554 | 继承整车动画 |
| [options/v5rs.glb](../public/models/options/v5rs.glb) | 951,452 | 143,970 | 继承整车动画 |
| [options/verticale-slr.glb](../public/models/options/verticale-slr.glb) | 900,900 | 132,490 | 继承整车动画 |
| [options/x5.glb](../public/models/options/x5.glb) | 1,139,516 | 142,112 | 继承整车动画 |
| [options/y1rs.glb](../public/models/options/y1rs.glb) | 1,018,284 | 158,938 | 继承整车动画 |
| [options/zero-slr.glb](../public/models/options/zero-slr.glb) | 891,112 | 132,154 | 继承整车动画 |
| [options/zonda.glb](../public/models/options/zonda.glb) | 726,128 | 121,868 | 继承整车动画 |

## 套件、传动实验室、圈刹、快拆与锁踏的变体

[传动实验室](CADENCE-LAB.md)单独加载 `variants/cadence.glb`。该文件包含曲柄、盘爪、后轮、拨链机构与链节等共享零件。表中的面数按基础网格统计，不含运行时按齿数生成的盘片及链节实例。换挡动画由 Three.js 实时驱动。

| 文件 | 字节 | 三角面 | 动画 |
| --- | ---: | ---: | --- |
| [variants/105-cassette.glb](../public/models/variants/105-cassette.glb) | 414,948 | 39,324 | L3_explode |
| [variants/105-crankset-bb.glb](../public/models/variants/105-crankset-bb.glb) | 5,288,224 | 929,244 | L3_explode |
| [variants/105-di2-cassette.glb](../public/models/variants/105-di2-cassette.glb) | 414,948 | 39,324 | L3_explode |
| [variants/105-di2-crankset-bb.glb](../public/models/variants/105-di2-crankset-bb.glb) | 5,288,224 | 929,244 | L3_explode |
| [variants/105-di2-front-derailleur.glb](../public/models/variants/105-di2-front-derailleur.glb) | 572,636 | 84,607 | L3_explode |
| [variants/105-di2-rear-derailleur.glb](../public/models/variants/105-di2-rear-derailleur.glb) | 1,108,096 | 172,211 | L3_explode、mech_shift |
| [variants/105-di2-shifter.glb](../public/models/variants/105-di2-shifter.glb) | 242,904 | 29,700 | L3_explode |
| [variants/105-front-derailleur.glb](../public/models/variants/105-front-derailleur.glb) | 375,216 | 52,839 | L3_explode |
| [variants/105-rear-derailleur.glb](../public/models/variants/105-rear-derailleur.glb) | 984,676 | 150,091 | L3_explode、mech_shift |
| [variants/105-shifter.glb](../public/models/variants/105-shifter.glb) | 255,408 | 30,948 | L3_explode |
| [variants/cadence.glb](../public/models/variants/cadence.glb) | 1,011,784 | 141,382 | 按挡位实时驱动 |
| [variants/chorus-cassette.glb](../public/models/variants/chorus-cassette.glb) | 435,700 | 41,540 | L3_explode |
| [variants/chorus-crankset-bb.glb](../public/models/variants/chorus-crankset-bb.glb) | 7,725,808 | 1,055,404 | L3_explode |
| [variants/chorus-front-derailleur.glb](../public/models/variants/chorus-front-derailleur.glb) | 355,804 | 48,531 | L3_explode |
| [variants/chorus-rear-derailleur.glb](../public/models/variants/chorus-rear-derailleur.glb) | 901,856 | 137,691 | L3_explode、mech_shift |
| [variants/chorus-shifter.glb](../public/models/variants/chorus-shifter.glb) | 260,376 | 31,576 | L3_explode |
| [variants/cleat-keo.glb](../public/models/variants/cleat-keo.glb) | 92,248 | 12,628 | L3_explode |
| [variants/cleat-spd-sl.glb](../public/models/variants/cleat-spd-sl.glb) | 92,328 | 12,640 | L3_explode |
| [variants/cleat-spd.glb](../public/models/variants/cleat-spd.glb) | 34,068 | 3,876 | L3_explode |
| [variants/cleat-speedplay.glb](../public/models/variants/cleat-speedplay.glb) | 199,216 | 28,996 | L3_explode |
| [variants/force-cassette.glb](../public/models/variants/force-cassette.glb) | 377,588 | 35,832 | L3_explode |
| [variants/force-crankset-bb.glb](../public/models/variants/force-crankset-bb.glb) | 2,328,196 | 359,674 | L3_explode |
| [variants/force-front-derailleur.glb](../public/models/variants/force-front-derailleur.glb) | 464,048 | 66,209 | L3_explode |
| [variants/force-rear-derailleur.glb](../public/models/variants/force-rear-derailleur.glb) | 1,084,400 | 166,911 | L3_explode、mech_shift |
| [variants/force-shifter.glb](../public/models/variants/force-shifter.glb) | 241,104 | 29,608 | L3_explode |
| [variants/qr-chorus.glb](../public/models/variants/qr-chorus.glb) | 1,796,132 | 237,389 | 继承整车动画 |
| [variants/qr-dura-ace.glb](../public/models/variants/qr-dura-ace.glb) | 1,842,848 | 246,720 | 继承整车动画 |
| [variants/qr-rival.glb](../public/models/variants/qr-rival.glb) | 1,769,320 | 240,524 | 继承整车动画 |
| [variants/qr-ultegra.glb](../public/models/variants/qr-ultegra.glb) | 1,823,588 | 243,220 | 继承整车动画 |
| [variants/quick-release-bora-wto.glb](../public/models/variants/quick-release-bora-wto.glb) | 348,988 | 41,336 | L3_explode、mech_qr |
| [variants/quick-release-pr-oxic.glb](../public/models/variants/quick-release-pr-oxic.glb) | 382,688 | 46,660 | L3_explode、mech_qr |
| [variants/quick-release-zonda.glb](../public/models/variants/quick-release-zonda.glb) | 349,004 | 41,336 | L3_explode、mech_qr |
| [variants/record-cassette.glb](../public/models/variants/record-cassette.glb) | 384,228 | 36,188 | L3_explode |
| [variants/record-crankset-bb.glb](../public/models/variants/record-crankset-bb.glb) | 7,772,312 | 1,045,687 | L3_explode |
| [variants/record-front-derailleur.glb](../public/models/variants/record-front-derailleur.glb) | 379,768 | 53,441 | L3_explode |
| [variants/record-rear-derailleur.glb](../public/models/variants/record-rear-derailleur.glb) | 926,320 | 143,036 | L3_explode、mech_shift |
| [variants/record-shifter.glb](../public/models/variants/record-shifter.glb) | 247,040 | 30,344 | L3_explode |
| [variants/red-cassette.glb](../public/models/variants/red-cassette.glb) | 384,760 | 35,788 | L3_explode |
| [variants/red-crankset-bb.glb](../public/models/variants/red-crankset-bb.glb) | 2,304,832 | 356,316 | L3_explode |
| [variants/red-front-derailleur.glb](../public/models/variants/red-front-derailleur.glb) | 464,284 | 66,199 | L3_explode |
| [variants/red-rear-derailleur.glb](../public/models/variants/red-rear-derailleur.glb) | 1,092,624 | 168,489 | L3_explode、mech_shift |
| [variants/red-shifter.glb](../public/models/variants/red-shifter.glb) | 243,708 | 29,920 | L3_explode |
| [variants/rim-brake-center-chorus.glb](../public/models/variants/rim-brake-center-chorus.glb) | 284,332 | 33,042 | L3_explode、mech_rim_brake |
| [variants/rim-brake-center-rival.glb](../public/models/variants/rim-brake-center-rival.glb) | 285,328 | 32,865 | L3_explode、mech_rim_brake |
| [variants/rim-brake-center-ultegra.glb](../public/models/variants/rim-brake-center-ultegra.glb) | 291,108 | 34,087 | L3_explode、mech_rim_brake |
| [variants/rim-brake-direct-chorus.glb](../public/models/variants/rim-brake-direct-chorus.glb) | 295,244 | 34,743 | L3_explode、mech_rim_brake |
| [variants/rim-brake-direct-dura-ace.glb](../public/models/variants/rim-brake-direct-dura-ace.glb) | 301,700 | 35,316 | L3_explode、mech_rim_brake |
| [variants/rim-brake-direct-rival.glb](../public/models/variants/rim-brake-direct-rival.glb) | 294,472 | 34,217 | L3_explode、mech_rim_brake |
| [variants/rim-brake-direct-ultegra.glb](../public/models/variants/rim-brake-direct-ultegra.glb) | 299,772 | 35,243 | L3_explode、mech_rim_brake |
| [variants/rim-brake-under.glb](../public/models/variants/rim-brake-under.glb) | 258,928 | 30,498 | L3_explode、mech_rim_brake |
| [variants/rival-cassette.glb](../public/models/variants/rival-cassette.glb) | 382,200 | 36,136 | L3_explode |
| [variants/rival-crankset-bb.glb](../public/models/variants/rival-crankset-bb.glb) | 2,187,148 | 335,219 | L3_explode |
| [variants/rival-front-derailleur.glb](../public/models/variants/rival-front-derailleur.glb) | 335,112 | 45,768 | L3_explode |
| [variants/rival-rear-derailleur.glb](../public/models/variants/rival-rear-derailleur.glb) | 895,412 | 138,148 | L3_explode、mech_shift |
| [variants/rival-shifter.glb](../public/models/variants/rival-shifter.glb) | 256,068 | 30,948 | L3_explode |
| [variants/speedplay-pedal-cleat.glb](../public/models/variants/speedplay-pedal-cleat.glb) | 476,092 | 71,404 | L3_explode、mech_clip |
| [variants/ultegra-cassette.glb](../public/models/variants/ultegra-cassette.glb) | 421,724 | 39,844 | L3_explode |
| [variants/ultegra-crankset-bb.glb](../public/models/variants/ultegra-crankset-bb.glb) | 5,457,364 | 958,634 | L3_explode |
| [variants/ultegra-front-derailleur.glb](../public/models/variants/ultegra-front-derailleur.glb) | 638,928 | 95,635 | L3_explode |
| [variants/ultegra-rear-derailleur.glb](../public/models/variants/ultegra-rear-derailleur.glb) | 1,111,760 | 172,762 | L3_explode、mech_shift |
| [variants/ultegra-shifter.glb](../public/models/variants/ultegra-shifter.glb) | 238,392 | 30,180 | L3_explode |
