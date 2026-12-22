// Front and seatstay calipers share a detail scene for each mechanism.
// The brake under the bottom bracket has a separate linkage.
export const rimBrakes = [
  { id: 'center-dura-ace', brand: 'Shimano', name: 'BR-R9200', arm: '对称双枢轴', release: '夹器拨杆' },
  { id: 'center-ultegra', brand: 'Shimano', name: 'BR-R8100', arm: '对称双枢轴', release: '夹器拨杆' },
  { id: 'center-rival', brand: 'SRAM', name: 'Rival 22', arm: '偏置双枢轴', release: '夹器拨杆' },
  { id: 'center-chorus', brand: 'Campagnolo', name: 'Chorus', arm: '镂空偏置双枢轴', release: '手柄横销' },
  { id: 'direct-dura-ace', brand: 'Shimano', name: 'BR-R9210', arm: '双柱直装', release: '夹器拨杆' },
  { id: 'direct-ultegra', brand: 'Shimano', name: 'BR-R8110', arm: '双柱直装', release: '夹器拨杆' },
  { id: 'direct-rival', brand: 'SRAM', name: 'S-900', arm: '双柱直装', release: '夹器拨杆' },
  { id: 'direct-chorus', brand: 'Campagnolo', name: 'Direct Mount', arm: '镂空双柱直装', release: '手柄横销' },
  { id: 'under', brand: 'Shimano', name: 'BR-RS811-R', arm: '下置双柱直装', release: '线管串联快放' },
].map((brake) => ({
  ...brake,
  file: brake.id === 'center-dura-ace' ? 'rim-brake' : 'rim-brake-' + brake.id,
  label: brake.brand + ' ' + brake.name,
  mount: brake.id.split('-')[0],
}))

export function rimBrake(id: string) {
  return rimBrakes.find((brake) => brake.id === id)!
}
