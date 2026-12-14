import { guides, lineups, shimanoSingle } from '../content/references'
import type { Reference } from '../content/references'
import { assembly, build } from '../state/build'
import './road.css'

function link(url: string, label: string) {
  return `<a href="${url}" target="_blank" rel="noopener noreferrer">${label} ↗</a>`
}

export function roadResults(query: string) {
  if (query.length < 2) return ''
  const term = query.replace(/^cp(?=\s|$)/, 'campagnolo')
  const shift = term.match(/ (di2|机械|电子)$/)?.[1]
  const name = shift ? term.slice(0, -shift.length - 1) : term
  return lineups
    .flatMap((lineup) => {
      const brand = lineup.brand.toLowerCase()
      return lineup.rows.flatMap((row) => {
        const title = `${row.series} ${row.generation}`
        const full = title.toLowerCase()
        if (name !== brand && !full.includes(name) && !(brand + ' ' + full).startsWith(name))
          return []
        const chart = row.charts.find((c) => !shift || c.label.toLowerCase().includes(shift))
        if (!chart) return []
        return [
          {
            exact: full === name || brand + ' ' + full === name,
            html: `<button data-id="groupset" data-chart="${chart.page}">
          ${title}<small>${lineup.brand} 公路套件${shift ? ' · ' + chart.label : ''}</small></button>`,
          },
        ]
      })
    })
    .sort((a, b) => Number(b.exact) - Number(a.exact))
    .map((result) => result.html)
    .join('')
}

export function roadLineups(overview = false) {
  const group = build.groupset
  return lineups
    .filter((item) => overview || item.brand === group.brand)
    .map((lineup) => {
      const rows = lineup.rows.map((row) => {
        const charts = row.charts.map((chart) => {
          const active = chart.build === group.id && (!chart.brake || chart.brake === build.brake)
          return `<div data-chart="${chart.page}">${link(new URL(chart.page, lineup.base).href, chart.label)}${active ? '<span>已选</span>' : ''}</div>`
        })
        return `<tr><th scope="row">${row.series}<small>${row.generation}</small></th>
        <td>${charts.join('')}</td></tr>`
      })
      return `<details class="road-lineup"${overview && lineup.brand === group.brand ? ' open' : ''}>
      <summary>${lineup.brand} ROAD · 公路套件系列</summary>
      <p>${lineup.intro}</p>
      <table aria-label="${lineup.brand} 公路套件系列与配置"><tbody>${rows.join('')}</tbody></table>
      ${lineup.brand === 'Shimano' ? `<p>另有跨系列的${link(shimanoSingle, '弯把液压碟刹 1×12 Di2')}。</p>` : ''}
      <p>${lineup.note}</p>
      ${link(lineup.index, lineup.brand + ' 官方系列总表')}
      <button class="library-link" data-library="${lineup.brand}">查阅 ${lineup.brand} 文档</button>
    </details>`
    })
    .join('')
}

function shimanoSpec(model: string) {
  const url = 'https://productinfo.shimano.com/en/product/' + model
  // The unsuffixed lever page shows no specifications until a side is selected.
  if (model.startsWith('ST-'))
    return link(url + '-L', '左手柄规格') + link(url + '-R', '右手柄规格')
  return link(url, model + ' 规格')
}

interface Source {
  spec?: string
  guide?: Reference
  label?: string
}
type Parts = Partial<Record<string, Source>>

// Both 105 variants share the transmission parts below, but use different
// derailleurs and manuals. FD-R7150 has its own Di2 manual.
const common105 = {
  crankset: 'FC-R7100',
  cassette: 'CS-R7101-12',
  chain: 'CN-M7100',
  caliper: 'BR-R7170',
  rotor: 'RT-CL700',
}

const shimanoModels: Record<
  string,
  {
    front: string
    frontGuide: Reference
    rear: string
    crankset: string
    cassette: string
    chain: string
    caliper: string
    rotor: string
    rimBrake?: string
  }
> = {
  'dura-ace': {
    front: 'FD-R9250',
    frontGuide: guides.di2Front,
    rear: 'RD-R9250',
    crankset: 'FC-R9200',
    cassette: 'CS-R9200-12',
    chain: 'CN-M9100',
    caliper: 'BR-R9270',
    rotor: 'RT-CL900',
    rimBrake: 'BR-R9200',
  },
  ultegra: {
    front: 'FD-R8150',
    frontGuide: guides.di2Front,
    rear: 'RD-R8150',
    crankset: 'FC-R8100',
    cassette: 'CS-R8101-12',
    chain: 'CN-M8100',
    caliper: 'BR-R8170',
    rotor: 'RT-CL800',
    rimBrake: 'BR-R8100',
  },
  '105-di2': { ...common105, front: 'FD-R7150', frontGuide: guides.di2Front105, rear: 'RD-R7150' },
  '105': {
    ...common105,
    front: 'FD-R7100-F',
    frontGuide: guides.mechanicalFront,
    rear: 'RD-R7100',
  },
}

function shimanoParts(cableLever: boolean): Parts {
  const group = build.groupset
  const model = shimanoModels[group.id]
  const electronic = group.shift === 'electronic'
  const hydraulic = electronic ? guides.di2Disc : guides.mechanicalDisc
  const lever = cableLever ? group.rim : group.disc
  return {
    shifter: { spec: lever && shimanoSpec(lever), guide: cableLever ? guides.rim : hydraulic },
    'front-derailleur': { spec: shimanoSpec(model.front), guide: model.frontGuide },
    'rear-derailleur': {
      spec: shimanoSpec(model.rear),
      guide: electronic ? guides.di2Rear : guides.mechanicalRear,
    },
    'di2-axs': { spec: shimanoSpec('BT-DN300'), guide: guides.di2, label: '公路 Di2 通用指南' },
    crankset: { spec: shimanoSpec(model.crankset), guide: guides.crank },
    'crank-cups': {
      spec: shimanoSpec(group.id === 'dura-ace' ? 'BB-R9100' : 'SM-BBR60'),
      guide: guides.crank,
    },
    chain: { spec: shimanoSpec(model.chain), guide: guides.chain },
    'chain-link': { spec: shimanoSpec('SM-CN910-12'), guide: guides.chain },
    cassette: { spec: shimanoSpec(model.cassette), guide: guides.cassette },
    caliper: { spec: shimanoSpec(model.caliper), guide: hydraulic },
    rotor: { spec: shimanoSpec(model.rotor), guide: guides.rotor },
    hose: { spec: shimanoSpec('SM-BH90-JK-SSR'), guide: hydraulic },
    'rim-brake': {
      spec: model.rimBrake && shimanoSpec(model.rimBrake),
      guide: guides.rim,
      label: '双枢轴圈刹手册',
    },
    'brake-cable': { guide: guides.rim, label: '圈刹与拉线手柄手册' },
    'shift-cable': { guide: guides.mechanicalDisc, label: '机械变速手柄手册' },
    'power-meter':
      build.meter === 'crank'
        ? { guide: guides.power, label: '双边曲柄功率计手册（对照）' }
        : undefined,
  }
}

function service(model: string, guide: Reference): Source {
  return {
    spec: link('https://www.sram.com/en/service/models/' + model, model.toUpperCase()),
    guide,
  }
}

const sramDrives: Record<string, { chain: string; cassette: string }> = {
  red: { chain: 'cn-red-e1', cassette: 'cs-xg-1290-e1' },
  force: { chain: 'cn-frc-d1', cassette: 'cs-xg-1270-e1' },
  rival: { chain: 'cn-1130-a1', cassette: 'cs-pg-1130-a1' },
}

function sramParts(cableLever: boolean): Parts {
  const id = build.groupset.id
  const red = id === 'red'
  const rival = id === 'rival'
  // The Force model uses the D2 system, whose service pages point to eTap AXS.
  const axs = red ? guides.axs : guides.etap
  const disc = rival
    ? service('sb-riv-hrd-a1', guides.rivalDisc)
    : service(red ? 'ed-red-e1' : 'ed-frc-d2', axs)
  const cable = service('sb-riv-b1', guides.rivalRim)
  return {
    shifter: cableLever ? cable : disc,
    'front-derailleur': rival
      ? service('fd-riv-b1', guides.rivalDerailleurs)
      : service(red ? 'fd-red-e-e1' : 'fd-frc-e-d2', axs),
    'rear-derailleur': rival
      ? service('rd-riv-b1', guides.rivalDerailleurs)
      : service(red ? 'rd-red-e-e1' : 'rd-frc-e-d2', axs),
    'di2-axs': { guide: axs, label: red ? 'Road AXS 中文手册' : 'eTap AXS 中文手册' },
    crankset: rival
      ? service('fc-riv-2x11-a1', guides.rivalRings)
      : service(red ? 'fc-red-e1' : 'fc-frc-d2', guides.dub),
    chain: service(sramDrives[id].chain, guides.sramChain),
    cassette: service(sramDrives[id].cassette, guides.sramCassette),
    caliper: disc,
    rotor: { spec: link('https://www.sram.com/en/service/models/rt-pln-a1', 'Paceline 碟片规格') },
    hose: { guide: rival ? guides.rivalDisc : guides.hrd },
    'rim-brake': service('rb-riv-b1', guides.rivalRim),
    'brake-cable': cable,
    'shift-cable': service('fd-riv-b1', guides.rivalDerailleurs),
  }
}

function campagnoloParts(cableLever: boolean): Parts {
  const wireless = build.groupset.id === 'record'
  const product = (page: string, guide?: Reference): Source => ({
    spec: link('https://www.campagnolo.com/us-en/' + page + '.html', '产品规格'),
    guide,
  })
  const cable = product('chorus-ergopower-controls/CCLCHORUS12S', guides.chorusRim)
  const disc = wireless
    ? product('super-record-wireless-ergopower-controls/CCLSUPERRECORDWRLDB12S', guides.wrlShifter)
    : product('chorus-ergopower-disc-brake-controls/CCLCHORUSDB12S', guides.chorusDisc)
  return {
    shifter: cableLever ? cable : disc,
    'front-derailleur': wireless
      ? product('super-record-wireless-front-derailleur/CFDSUPERRECORDWRLDB12S', guides.wrlFront)
      : product('chorus-front-derailleur/CFDCHORUS12S', guides.chorusFront),
    'rear-derailleur': wireless
      ? product('super-record-wireless-rear-derailleur/CRDSUPERRECORDWRLDB12S', guides.wrlRear)
      : product('chorus--rear-derailleur/CRDCHORUS12S', guides.chorusRear),
    'di2-axs': product('super-record-wireless-batteries/CPOSUPERRECORDWRLDB12S', guides.wrl),
    crankset: wireless
      ? product('super-record-wireless-crankset/CFCSUPERRECORDWRLDB12S', guides.wrlCrank)
      : product('chorus-crankset-12x2-speed/CFCCHORUS12S', guides.chorusCrank),
    'crank-cups': { guide: guides.cpCups },
    chain: product(
      wireless
        ? 'super-record-12-speed-chain/CCNSUPERRECORDWRLDB12S'
        : 'chorus-12-speed-chain/CCNCHORUS12S',
      guides.cpChain,
    ),
    cassette: wireless
      ? product(
          'super-record-12-speed-wireless-sprockets/CCSSUPERRECORDWRLDB12S',
          guides.wrlCassette,
        )
      : product('chorus-12-speed-sprockets/CCSCHORUS12S', guides.chorusCassette),
    caliper: product(
      wireless
        ? 'super-record-wireless-caliper/CCPSUPERRECORDWRLDB12S'
        : 'caliper-campagnolo/CCPSUPERRECORDDB12S',
      guides.cpBrakes,
    ),
    rotor: product(
      wireless ? 'campagnolo-rotor-03/CROSUPERRECORDDB12S' : 'campagnolo-rotor/CROCHORUSDB12S',
      guides.cpBrakes,
    ),
    hose: { guide: guides.cpBrakes },
    'rim-brake': product('chorus-brakes/CBRCHORUS12S'),
    'brake-cable': cable,
    'shift-cable': { guide: guides.chorusFront },
  }
}

const sources: Record<string, (cableLever: boolean) => Parts> = {
  Shimano: shimanoParts,
  SRAM: sramParts,
  Campagnolo: campagnoloParts,
}

export function roadDocuments(part: string, parent: string) {
  if (parent === 'cable-caliper' || part === 'disc-cable')
    return `<div class="road-docs"><strong>TRP 官方资料</strong>
      ${link('https://trpcycling.com/products/spyre', 'Spyre 双边线拉碟刹 · Flat Mount')}</div>`
  const brand = build.groupset.brand
  const documents = sources[brand](assembly(part).actuation === 'cable')
  // The sprockets and rotor shown in the derailleur and caliper scenes
  // have their own specifications, independent of the parent assembly.
  const doc =
    documents[part] ??
    documents[{ 'rd-sprockets': 'cassette', 'caliper-disc': 'rotor' }[part] ?? parent]
  if (!doc) return ''
  const guide = doc.guide
  const label = guide?.format === 'PDF' ? guide.type + ' PDF' : '中文手册'
  return `<div class="road-docs"><strong>${brand} 官方资料</strong>
    ${doc.spec ?? ''}
    ${guide ? link(guide.url, doc.label ?? label) : ''}
    <button class="library-link" data-library="${brand}">全部文档</button></div>`
}
