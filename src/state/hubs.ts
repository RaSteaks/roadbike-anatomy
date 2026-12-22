// Each entry represents a particular construction, not every hub sold by a brand.
// Several wheel presets can use the same drive inside different shells.
export const hubSystems = [
  {
    id: 'shimano',
    owner: 'hub-shimano',
    shell: 'c36',
    title: 'Shimano DURA-ACE C36',
    label: 'DIRECT ENGAGEMENT',
    note: '杯锥滚珠 · 滑环与双弹簧 · HG L2',
    source:
      'https://si.shimano.com/en/pdfs/ev/WH-R9270-C36-TL-R-4827/EV-WH-R9270-C36-TL-R-4827B.pdf',
    sourceName: 'Shimano 后轮零件图',
  },
  {
    id: 'exp',
    owner: 'hub',
    shell: 'arc',
    title: 'DT Swiss Ratchet EXP',
    label: '单簧端面棘轮',
    note: '鼓壳侧固定 · 塔基侧浮动',
    source: 'https://www.dtswiss.com/en/wheels/wheels-technology/ratchet-exp-technology',
    sourceName: 'Ratchet EXP 结构',
  },
  {
    id: 'classic',
    owner: 'hub',
    shell: 'arc',
    title: 'DT Swiss Ratchet',
    label: '双簧端面棘轮',
    note: '两片浮动齿环 · 两只锥簧',
    source: 'https://www.dtswiss.com/en/wheels/ratchet-overview',
    sourceName: 'DT Swiss 棘轮对照',
  },
  {
    id: 'enve',
    owner: 'hub-enve',
    shell: 'ses',
    title: 'ENVE INNERDRIVE',
    label: '大直径内花键棘轮',
    note: '42 mm 端齿 · 波簧专利示例',
    source: 'https://enve.com/pages/innerdrive-hubs',
    sourceName: 'ENVE 棘轮规格',
  },
  {
    id: '176d',
    owner: 'hub-pawl',
    shell: 'zipp',
    title: 'Zipp 176D',
    label: '三爪同步',
    note: '三爪同时落座 · 每圈 36 点',
    source: 'https://www.sram.com/en/zipp/campaigns/zipp-hub-technology',
    sourceName: 'Zipp 花鼓技术',
  },
  {
    id: 'zr1',
    owner: 'hub-pawl',
    shell: 'zipp',
    title: 'Zipp ZR1',
    label: '六爪错相',
    note: '两组三爪 · 每圈 66 点',
    source: 'https://www.sram.com/en/zipp/campaigns/zipp-hub-technology',
    sourceName: 'Zipp 花鼓技术',
  },
  {
    id: 'onyx',
    owner: 'hub-onyx',
    shell: 'onyx',
    title: 'Onyx Vesper',
    label: '楔块离合器',
    note: '光滑滚道 · 无固定齿距',
    source: 'https://onyxrp.com/tech/',
    sourceName: 'Onyx 楔块结构',
  },
] as const

export type HubSystem = (typeof hubSystems)[number]

export function shortHubTitle(system: HubSystem) {
  if (system.id === 'shimano') return 'Shimano C36'
  if (system.id === 'exp') return 'DT Swiss EXP'
  return system.title
}

export function hubPreview(system: HubSystem, fallback: string) {
  // Two pairs share their GLB, but each needs a distinct static still.
  return system.id === 'classic' || system.id === 'zr1' ? 'hub-' + system.id : fallback
}

export function wheelHub(wheel: { id: string; shell?: string; track?: string }) {
  // QR wheels retain their own shells, end caps and lacing. The mechanism
  // library is a separate comparison, never a replacement disc hub.
  if (wheel.track) return hubSystem(wheel.id === 'pr-oxic' ? 'classic' : '176d')!
  // Black Inc has its own exterior. Only the separate cutaway uses the
  // existing pawl example, explicitly labelled as a comparison in the UI.
  if (wheel.shell) return hubSystem('176d')!
  // The Rapide CLX II uses Roval's own shell with DT 180 EXP 36T internals.
  const shell = wheel.id === 'rapide' ? 'arc' : wheel.id
  return hubSystems.find((item) => item.shell === shell)!
}

export function hubSystem(id?: string) {
  return hubSystems.find((item) => item.id === id)
}

export function hubOwner(id?: string) {
  return hubSystems.find((item) => item.owner === id)
}
