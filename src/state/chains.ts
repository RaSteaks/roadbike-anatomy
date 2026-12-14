// Road chains shown in the chain detail. Each entry is one construction;
// several groupsets share it. Blender's `chainType` extras use these ids.
export const chains = [
  {
    id: 'm9100',
    brand: 'Shimano',
    model: 'DURA-ACE CN-M9100',
    label: 'HYPERGLIDE+ · 中空销',
    speeds: '12 速',
    pin: '中空销',
    link: 'SM-CN910-12 快扣',
    note: '内板下缘加长，外板压出销孔凸环，销钉中空',
    source: 'https://bike.shimano.com/products/components/pdp.P-CN-M9100.html',
    sourceName: 'Shimano CN-M9100 规格',
    kits: ['dura-ace'],
  },
  {
    id: 'm8100',
    brand: 'Shimano',
    model: 'ULTEGRA CN-M8100 / 105 CN-M7100',
    label: 'HYPERGLIDE+ · 实心销',
    speeds: '12 速',
    pin: '实心销',
    link: 'SM-CN910-12 快扣',
    note: '链板外形与 M9100 相同，销钉实心，表面处理不同',
    source: 'https://bike.shimano.com/en-NA/products/components/pdp.P-CN-M8100.html',
    sourceName: 'Shimano CN-M8100 规格',
    kits: ['ultegra', '105-di2', '105'],
  },
  {
    id: 'red',
    brand: 'SRAM',
    model: 'RED CN-RED-E1',
    label: 'Flattop · 中空销 · 镂空板',
    speeds: '12 / 13 速',
    pin: 'HollowPin 中空销',
    link: 'Flattop PowerLock',
    note: '链板一侧边缘平直，外板与内板开减重窗',
    source: 'https://www.sram.com/en/sram/models/cn-red-e1',
    sourceName: 'SRAM RED 链条规格',
    kits: ['red'],
  },
  {
    id: 'force',
    brand: 'SRAM',
    model: 'Force CN-FRC-D1',
    label: 'Flattop · 实心销',
    speeds: '12 / 13 速',
    pin: '实心销',
    link: 'Flattop PowerLock',
    note: 'Flattop 外形，不开减重窗，销钉实心',
    source: 'https://www.sram.com/en/sram/models/cn-frc-d1',
    sourceName: 'SRAM Force 链条规格',
    kits: ['force'],
  },
  {
    id: 'pc1130',
    brand: 'SRAM',
    model: 'PC-1130',
    label: '11 速 · 实心销',
    speeds: '11 速',
    pin: '实心铆销',
    link: 'PowerLock 11 速',
    note: '传统 8 字形链板，镀镍外板与抛光内板',
    source: 'https://www.sram.com/en/sram/models/cn-1130-a1',
    sourceName: 'SRAM PC-1130 规格',
    kits: ['rival'],
  },
  {
    id: 'generic',
    brand: '通用',
    model: '滚子链结构示意',
    label: '传统链板 · 快扣示意',
    speeds: '—',
    pin: '实心销',
    link: '两片互锁快扣',
    note: 'Campagnolo 套件沿用通用结构，链板与接头细节未按原厂建模',
    source: 'https://www.campagnolo.com/',
    sourceName: 'Campagnolo 官网',
    kits: ['record', 'chorus'],
  },
] as const

export type Chain = (typeof chains)[number]

export function chainType(id?: string) {
  return chains.find((item) => item.id === id)
}

export function kitChain(groupset: string): Chain {
  return chains.find((item) => (item.kits as readonly string[]).includes(groupset)) ?? chains[0]
}
