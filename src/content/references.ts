import shimano from '../../content/shimano-road.json'
import sram from '../../content/sram-road.json'
import campagnolo from '../../content/campagnolo-road.json'

export interface Lineup {
  brand: string
  index: string
  base: string
  intro: string
  note: string
  rows: {
    series: string
    generation: string
    charts: { page: string; label: string; build?: string; brake?: string }[]
  }[]
}

export const lineups: Lineup[] = [
  {
    brand: 'Shimano',
    index: 'https://productinfo.shimano.com/en/lineup',
    base: 'https://productinfo.shimano.com/en/lineup/',
    intro: '配置按「牙盘片数 × 飞轮片数」标注，Di2 表示电子变速。点击配置查看官方配件表。',
    note: '图鉴可装配 R9200、R8100 和 R7100 的双盘公路版。其他配置仅供查阅。',
    rows: shimano,
  },
  {
    brand: 'SRAM',
    index: 'https://www.sram.com/en/sram/road',
    base: 'https://www.sram.com/en/sram/road/series/',
    intro:
      '公路 AXS 系列包括 RED、Force 和 Rival。表中列出双盘配置。SRAM 将 XPLR 和 Apex 归入 Gravel。',
    note: '图鉴选用 RED AXS E1、Force AXS D2 和机械变速的 Rival 22。D2 与 E1 对应不同代次的手册。',
    rows: sram,
  },
  {
    brand: 'Campagnolo',
    index: 'https://www.campagnolo.com/us-en/road/groupsets-for-racing-bicycles/',
    base: 'https://www.campagnolo.com/us-en/',
    intro:
      'Super Record 13 与 Record 13 均采用无线电子变速，分为公路双盘、All Road 双盘和公路单盘。下方另列 12 速版本。',
    note: '图鉴选用 Super Record Wireless 12s 和 Chorus 12s。前者附原厂配置表，区别于 S Wireless 版本。',
    rows: campagnolo,
  },
]

export const shimanoSingle =
  'https://productinfo.shimano.com/en/lineup/hydraulic-disc-brake-for-drop-handlebar-1x12-di2'

export interface Reference {
  brand: string
  series: string[]
  title: string
  type: '白皮书' | '系列与配置' | '技术手册' | '用户手册' | '兼容表' | '文档库'
  format: string
  url: string
  preview?: string
}

const shimano12 = ['DURA-ACE', 'ULTEGRA', '105']
const axs = ['RED', 'Force', 'Rival']
const superRecord = ['Super Record']
const chorus = ['Chorus']
const sramPDF = 'https://www.sram.com/globalassets/document-hierarchy/user-manuals/sram-road/'

function shimanoGuide(id: string, title: string, series = shimano12): Reference {
  return {
    brand: 'Shimano',
    series,
    title,
    type: id.startsWith('um/') ? '用户手册' : '技术手册',
    format: '中文网页',
    url: 'https://si.shimano.com/zh-CN/' + id,
  }
}

function sramGuide(path: string, title: string, series = axs): Reference {
  return {
    brand: 'SRAM',
    series,
    title,
    type: '用户手册',
    format: '中文网页',
    url: 'https://docs.sram.com/zh-CN/publications/' + path,
  }
}

function rivalGuide(path: string, title: string): Reference {
  return {
    brand: 'SRAM',
    series: ['Rival'],
    title,
    type: '用户手册',
    format: 'PDF',
    url: sramPDF + path,
  }
}

// Several Campagnolo manuals cover more series than their file names indicate.
// Titles and applicability follow the manufacturer's product download lists.
function campagnoloGuide(id: string, title: string, series = superRecord): Reference {
  return {
    brand: 'Campagnolo',
    series,
    title,
    type: id.includes('-UM') ? '用户手册' : '技术手册',
    format: 'PDF',
    url: 'https://media.campagnolo.com/seecommerce/original/' + id,
  }
}

// Component panels and the library share the same document objects.
export const guides = {
  di2: shimanoGuide('dm/RAGN010', '公路 Di2 通用指南'),
  di2Front: shimanoGuide('dm/RAFD010', 'Di2 前拨 · FD-R9250 / R8150', ['DURA-ACE', 'ULTEGRA']),
  di2Front105: shimanoGuide('dm/RAFD011', '105 Di2 前拨 · FD-R7150', ['105']),
  mechanicalFront: shimanoGuide('dm/RAFD012', '105 机械前拨 · FD-R7100', ['105']),
  di2Rear: shimanoGuide('dm/RARD010', 'Di2 后拨 · RD-R9250 / R8150 / R7150'),
  mechanicalRear: shimanoGuide('dm/RARD011', '105 机械后拨 · RD-R7100', ['105']),
  di2Disc: shimanoGuide('dm/RADBR10', '液压碟刹与 Di2 双控手柄'),
  mechanicalDisc: shimanoGuide('dm/RADBR02', '液压碟刹与机械变速手柄', ['105']),
  rim: shimanoGuide('dm/RACBR10', '双枢轴圈刹与 Di2 手柄', ['DURA-ACE', 'ULTEGRA']),
  crank: shimanoGuide('dm/RAFC010', '公路曲柄组与中轴'),
  power: shimanoGuide('dm/RAFC011', '双边曲柄功率计', ['DURA-ACE', 'ULTEGRA']),
  chain: shimanoGuide('dm/MACN001', '12 速链条与快扣'),
  cassette: shimanoGuide('dm/RACS010', '12 速卡式飞轮'),
  rotor: shimanoGuide('um/8VR0A', '液压碟刹与碟片'),
  axs: sramGuide(
    '6TmfV97fHWv8kvGXVegoTy/UM%20-%20Road%20AXS%20and%20XPLR%20AXS',
    'Road AXS 与 XPLR AXS · E1',
  ),
  etap: sramGuide('2bJvdvYz3DCAfCZVNeUucG/UM%20-%20eTap%20AXS', 'eTap AXS · 含 Force D2'),
  dub: sramGuide(
    '7unL17qdyCWxTL38aPmYJ0/UM%20-%20DUB%20Cranksets%20and%20Bottom%20Brackets',
    'DUB 曲柄组与中轴',
  ),
  sramCassette: sramGuide('2cG2yNlJjDq98qJIYqGxWd/UM%20-%20Cassettes', 'XD、XDR 与花键式飞轮'),
  sramChain: sramGuide('6sfLCOGTn6FE98W8vXLqm0/UM%20-%20Chains', '链条与 PowerLock 快扣'),
  hrd: sramGuide(
    '2wamQedjkGP8QebD5HQiiC/BM%20-%20Hydraulic%20Road%20Disc%20%28HRD%29%20Brake%20Hose%20Shortening%20and%20Bleed%20Manual',
    '公路液压碟刹油管与排气',
  ),
  rivalDerailleurs: rivalGuide(
    'drivetrain/95-7618-000-000-rev-d-sram-22-derailleurs.pdf',
    'SRAM 22 机械前拨与后拨',
  ),
  rivalRim: rivalGuide(
    'brakes/road-mechanical-shifter-and-rim-brake-user-manual.pdf',
    '机械变速手柄与圈刹',
  ),
  rivalDisc: rivalGuide('brakes/hrd-shift-brake-lever-and-caliper-eeu.pdf', 'HRD 刹变手柄与卡钳'),
  rivalRings: rivalGuide('drivetrain/chainrings-and-spider-user-manual.pdf', '盘片与盘爪'),
  axsFit: {
    brand: 'SRAM',
    series: axs,
    title: 'AXS 组件兼容表',
    type: '兼容表',
    format: 'PDF',
    url: 'https://www.sram.com/globalassets/document-hierarchy/compatibility-map/road/axs-components-compatibility-map.pdf',
  },
  super13: campagnoloGuide('C-RD-SUPER-RECORD-13-UM1', 'Super Record 13 后拨'),
  record13: campagnoloGuide('C-RD-RECORD-13-UM1', 'Record 13 后拨 · Platform 13', ['Record']),
  super13Setup: campagnoloGuide('C-CL-SUPER-RECORD-13-TM2EN', 'Super Record 13 配对与诊断'),
  super13Road: {
    brand: 'Campagnolo',
    series: superRecord,
    title: 'Super Record 公路 2×13 零件配置表',
    type: '系列与配置',
    format: 'PDF',
    url: 'https://media.campagnolo.com/seecommerce/original/C-CL-SUPER-RECORD-13-GC1',
  },
  record13Road: {
    brand: 'Campagnolo',
    series: ['Record'],
    title: 'Record 公路 2×13 零件配置表',
    type: '系列与配置',
    format: 'PDF',
    url: 'https://media.campagnolo.com/seecommerce/original/C-CL-RECORD-13-GC3',
  },
  wrlFit: {
    brand: 'Campagnolo',
    series: superRecord,
    title: 'Super Record Wireless 12s 兼容表',
    type: '兼容表',
    format: 'PDF',
    url: 'https://media.campagnolo.com/seecommerce/original/C-CL-SUPER-RECORD-WRL-DB-12S-CT1EN',
  },
  wrl: campagnoloGuide(
    'C-CL-SUPER-RECORD-S-WRL-DB-12S-TM2EN',
    'Super Record Wireless 12s 配对与诊断',
  ),
  wrlShifter: campagnoloGuide(
    'C-CL-SUPER-RECORD-S-WRL-DB-12S-UM1',
    '无线 12 速 Ergopower 手柄与卡钳',
  ),
  wrlFront: campagnoloGuide('C-FD-SUPER-RECORD-S-WRL-DB-12S-UM1', 'Super Record Wireless 12s 前拨'),
  wrlRear: campagnoloGuide('C-RD-SUPER-RECORD-WRL-DB-12S-UM1', 'Super Record Wireless 12s 后拨'),
  wrlCrank: campagnoloGuide('C-FC-SUPER-RECORD-WRL-DB-12S-UM1', 'Super Record Wireless 12s 曲柄组'),
  wrlCassette: campagnoloGuide(
    'C-CS-SUPER-RECORD-WRL-DB-12S-UM1',
    'Super Record Wireless 12s 飞轮',
  ),
  chorusFront: campagnoloGuide('C-FD-SUPER-RECORD-12S-TM1EN', '12 速机械前拨', [
    'Super Record',
    'Chorus',
  ]),
  chorusRear: campagnoloGuide(
    'C-RD-CHORUS-12S-TM1EN',
    'Chorus 机械后拨 · 12 / 13 速共用手册',
    chorus,
  ),
  chorusDisc: campagnoloGuide(
    'C-CL-SUPER-RECORD-EPS-12S-TM6EN',
    'Ergopower 手柄 · 12 / 13 速共用手册',
    chorus,
  ),
  chorusRim: campagnoloGuide('C-CL-CHORUS-12S-UM1', 'Chorus 12s Ultra-Shift 圈刹手柄', chorus),
  chorusCrank: campagnoloGuide(
    'C-FC-SUPER-RECORD-13-PM-TM1EN',
    'Ultra-Torque 12 / 13 速曲柄组',
    chorus,
  ),
  chorusCassette: campagnoloGuide('C-CS-SUPER-RECORD-12S-TM1EN', '12 速机械套件飞轮', chorus),
  cpCups: campagnoloGuide('C-FC-SUPER-RECORD-13-PM-TM4EN', 'Pro-Tech 与 Ultra-Torque 中轴碗杯', [
    'Super Record',
    'Chorus',
  ]),
  cpChain: campagnoloGuide('C-CN-POTENZA-11S-TM1EN', '11 / 12 速链条与 C-Link、HD-Link', [
    'Super Record',
    'Chorus',
  ]),
  cpBrakes: campagnoloGuide('C-CL-SUPER-RECORD-EPS-DB-11S-TM7EN', '11 / 12 / 13 速液压碟刹系统', [
    'Super Record',
    'Record',
    'Chorus',
  ]),
} satisfies Record<string, Reference>

export const references: Reference[] = [
  {
    brand: 'Factor',
    series: ['ONE'],
    title: 'ONE · 宽叉冠、前置转向与一体把',
    preview: 'factor-one',
    type: '系列与配置',
    format: '英文网页',
    url: 'https://factorbikes.com/bikes/one',
  },
  {
    brand: 'Factor',
    series: ['OSTRO VAM'],
    title: 'OSTRO VAM · 头管与气动座杆',
    preview: 'ostro-vam',
    type: '系列与配置',
    format: '英文网页',
    url: 'https://factorbikes.com/bikes/ostro-vam',
  },
  {
    brand: 'Factor',
    series: ['MONZA'],
    title: 'MONZA · 车架储物舱与 HB04 把组',
    preview: 'monza',
    type: '系列与配置',
    format: '英文网页',
    url: 'https://factorbikes.com/bikes/monza',
  },
  {
    brand: 'Factor',
    series: ['O2 VAM'],
    title: 'O2 VAM · 轻量管型与外套式座杆',
    preview: 'o2-vam',
    type: '系列与配置',
    format: '英文网页',
    url: 'https://factorbikes.com/bikes/o2-vam',
  },
  {
    brand: 'Black Inc',
    series: ['48|58', '28|33', 'FIVE'],
    title: '公路轮组 · 框高与辐条结构',
    preview: 'black-five',
    type: '系列与配置',
    format: '英文网页',
    url: 'https://factorbikes.com/black-inc-wheels',
  },
  {
    brand: 'Black Inc',
    series: ['AB02', 'AB03', 'HB04', 'Road'],
    title: '公路把组 · 一体把、延伸把与分体把',
    preview: 'ab03',
    type: '系列与配置',
    format: '英文网页',
    url: 'https://factorbikes.com/parts-accessories',
  },
  {
    brand: 'Specialized',
    series: ['Tarmac SL8'],
    title: 'Tarmac SL8 气动设计与轻量化',
    preview: 'sl8',
    type: '白皮书',
    format: '英文 PDF',
    url: 'https://specialized.a.bigcontent.io/v1/static/ROAD-5793-White-Paper-2023-Tarmac-SL8',
  },
  {
    brand: 'Zipp',
    series: ['TSE'],
    preview: 'zipp',
    title: '轮组、轮胎与路面的系统效率',
    type: '白皮书',
    format: '英文 PDF',
    url: 'https://www.sram.com/globalassets/publicsites/cms-campaign-pages-not-story-pages/zipp/totalsystemeffeciency/pdf-downloads/tse-explained2.pdf',
  },
  {
    brand: 'Shimano',
    series: [],
    title: 'Shimano 技术文档与分解图',
    type: '文档库',
    format: '中文网页',
    url: 'https://si.shimano.com/zh-CN/',
  },
  {
    brand: 'SRAM',
    series: [],
    title: 'SRAM 产品服务与技术文档',
    type: '文档库',
    format: '英文网页',
    url: 'https://www.sram.com/en/service/documents',
  },
  {
    brand: 'Campagnolo',
    series: [],
    title: 'Campagnolo 技术文档与零件目录',
    type: '文档库',
    format: '英文网页',
    url: 'https://www.campagnolo.com/us-en/technical-support-area/documentation/',
  },
  ...Object.values(guides),
  {
    brand: 'Shimano',
    series: shimano12,
    title: '弯把液压碟刹 1×12 Di2',
    type: '系列与配置',
    format: '英文网页',
    url: shimanoSingle,
  },
]
for (const lineup of lineups) {
  references.push({
    brand: lineup.brand,
    series: [],
    type: '系列与配置',
    title: lineup.brand + ' 公路系列总表',
    format: '英文网页',
    url: lineup.index,
  })
  for (const row of lineup.rows) {
    for (const chart of row.charts) {
      references.push({
        brand: lineup.brand,
        series: [row.series],
        type: '系列与配置',
        title: row.series + ' ' + row.generation + ' · ' + chart.label,
        format: chart.page.startsWith('https://media.campagnolo.com/') ? 'PDF' : '英文网页',
        url: new URL(chart.page, lineup.base).href,
      })
    }
  }
}
