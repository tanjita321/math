/* 年級學期清單（數學 GRADES、國語 CGRADES）。ready: true 代表題庫已完成；file 是題庫檔名（放在 data 資料夾）。 */
window.GRADES = [
  { id: '1a', name: '一上', full: '一年級上學期', ready: true, file: 'g1a.js' },
  { id: '1b', name: '一下', full: '一年級下學期', ready: true, file: 'g1b.js' },
  { id: '2a', name: '二上', full: '二年級上學期', ready: false, file: 'g2a.js' },
  { id: '2b', name: '二下', full: '二年級下學期', ready: false, file: 'g2b.js' },
  { id: '3a', name: '三上', full: '三年級上學期', ready: false, file: 'g3a.js' },
  { id: '3b', name: '三下', full: '三年級下學期', ready: false, file: 'g3b.js' },
  { id: '4a', name: '四上', full: '四年級上學期', ready: false, file: 'g4a.js' },
  { id: '4b', name: '四下', full: '四年級下學期', ready: false, file: 'g4b.js' },
  { id: '5a', name: '五上', full: '五年級上學期', ready: false, file: 'g5a.js' },
  { id: '5b', name: '五下', full: '五年級下學期', ready: false, file: 'g5b.js' },
  { id: '6a', name: '六上', full: '六年級上學期', ready: false, file: 'g6a.js' },
  { id: '6b', name: '六下', full: '六年級下學期', ready: false, file: 'g6b.js' },
];

/* 國語（學校用南一版，範圍對齊南一課次，題目句子自編） */
window.CGRADES = [
  { id: 'c1a', name: '一上', full: '一年級上學期', ready: true, file: 'c1a.js' },
  { id: 'c1b', name: '一下', full: '一年級下學期', ready: false, file: 'c1b.js' },
];
