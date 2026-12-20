(() => {
  const root = document.querySelector('#gallery');
  const grid = root.querySelector('.arch-grid');
  const filters = root.querySelector('.arch-filters');
  const status = root.querySelector('[role=status]');
  const dialog = root.querySelector('dialog');
  const stage = dialog.querySelector('.arch-stage');
  const image = stage.querySelector('img');
  const [minus, plus, reset, close] = dialog.querySelectorAll('button');
  const cases = new Map([
    ['aws-config-banking', 'aws-config-banking.html'],
    ['packer-red-hat-ami', 'packer-red-hat-ami.html'],
    ['sap-sales-forecast', 'sap-sales-forecast.html'],
    ['serverless-landing-zone', 'serverless-landing-zone.html'],
    ['hybrid-data-lake', 'hybrid-data-lake.html'],
    ['pharma-forecasting', 'pharma-forecasting.html'],
    ['checkmk', 'cloudwatch-checkmk.html'],
    ['brar', 'brar-classification.html'], ['skin-cancer', 'skin-cancer-classification.html'],
    ['kit-digital', 'kit-digital-case-study.html'], ['hackathon', 'aws-hackathon-2025.html']
  ]);
  const pointers = new Map();
  let x = 0, y = 0, scale = 1, fit = 1;
  function paint() {
    const constrain = (pos, size, view) => size <= view ? (view-size)/2 : Math.max(view-size, Math.min(0,pos));
    x = constrain(x,image.naturalWidth*scale,stage.clientWidth);
    y = constrain(y,image.naturalHeight*scale,stage.clientHeight);
    image.style.transform = 'translate('+x+'px,'+y+'px) scale('+scale+')';
  }
  function fitImage() {
    if (!dialog.open || !image.naturalWidth) return;
    fit = scale = Math.min(stage.clientWidth/image.naturalWidth, stage.clientHeight/image.naturalHeight);
    paint();
  }
  function zoom(factor, cx=stage.clientWidth/2, cy=stage.clientHeight/2) {
    const next = Math.max(fit, Math.min(fit*16,scale*factor));
    x = cx-(cx-x)*next/scale;
    y = cy-(cy-y)*next/scale;
    scale = next;
    paint();
  }
  image.onload = fitImage;
  image.onerror = () => { image.alt = 'Diagram unavailable. Please try again later.'; };
  new ResizeObserver(fitImage).observe(stage);
  minus.onclick = () => zoom(1/1.5);
  plus.onclick = () => zoom(1.5);
  reset.onclick = fitImage;
  close.onclick = () => dialog.close();
  dialog.onclose = () => pointers.clear();
  stage.onwheel = e => {
    e.preventDefault();
    zoom(Math.exp(-e.deltaY*0.002),e.clientX-stage.getBoundingClientRect().left,e.clientY-stage.getBoundingClientRect().top);
  };
  stage.ondblclick = e => scale > fit ? fitImage() : zoom(2.5,e.offsetX,e.offsetY);
  function gesture() {
    const [a,b=a] = pointers.values();
    return [(a[0]+b[0])/2,(a[1]+b[1])/2,Math.hypot(a[0]-b[0],a[1]-b[1])];
  }
  stage.onpointerdown = e => {
    stage.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId,[e.offsetX,e.offsetY]);
  };
  stage.onlostpointercapture = e => pointers.delete(e.pointerId);
  stage.onpointermove = e => {
    if (!pointers.has(e.pointerId)) return;
    const [ax,ay,ad] = gesture();
    pointers.set(e.pointerId,[e.offsetX,e.offsetY]);
    const [bx,by,bd] = gesture();
    x += bx-ax; y += by-ay;
    zoom(ad ? bd/ad : 1,bx,by);
  };
  dialog.onkeydown = e => {
    const action = new Map([['+',plus.onclick],['=',plus.onclick],['-',minus.onclick],['0',fitImage],
      ['ArrowLeft',()=>x+=60],['ArrowRight',()=>x-=60],['ArrowUp',()=>y+=60],['ArrowDown',()=>y-=60]]).get(e.key);
    if (action) { e.preventDefault(); action(); paint(); }
  };
  function add(parent,tag,text) {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    return parent.appendChild(node);
  }
  function card(row) {
    const article = add(grid,'article');
    const button = add(article,'button');
    button.setAttribute('aria-label','View '+row.title);
    const thumb = add(button,'img');
    thumb.loading = 'lazy';
    thumb.alt = row.title;
    thumb.src = row.thumbnail;
    add(button,'span','⤢ Zoom');
    button.onclick = () => {
      dialog.querySelector('strong').textContent = image.alt = row.title;
      dialog.showModal();
      image.src = row.image;
      stage.focus();
    };
    const info = add(article,'div');
    add(info,'small',row.category);
    add(info,'h3',row.title);
    if (row.description) add(info,'p',row.description);
    if (cases.has(row.case)) add(info,'a','Read case study →').href = cases.get(row.case);
  }
  async function load() {
    try {
      const response = await fetch('images/architecture-gallery/architectures.json',{cache:'no-store'});
      if (!response.ok) throw Error(response.status);
      const rows = await response.json();
      status.textContent = rows.length ? '' : 'Diagrams coming soon.';
      if (!rows.length) return;
      for (const name of new Set(['All',...rows.map(row=>row.category)])) {
        const button = add(filters,'button',name);
        button.onclick = () => {
          for (const node of filters.children) node.setAttribute('aria-pressed',String(node===button));
          grid.replaceChildren();
          rows.filter(row=>name==='All'||row.category===name).forEach(card);
        };
      }
      filters.firstChild.click();
      const selected = new URLSearchParams(location.search).get('architecture');
      if (cases.has(selected) && rows.some(row => row.case === selected)) {
        const matches = rows.filter(row => row.case === selected);
        grid.replaceChildren();
        for (const button of filters.children) button.setAttribute('aria-pressed','false');
        matches.forEach(card);
        status.textContent = 'Showing diagrams for this case study.';
        filters.addEventListener('click', () => { status.textContent = ''; }, {once:true});
      }
    } catch (error) {
      status.textContent = 'Could not load the diagrams. Please refresh the page.';
      console.error(error);
    }
  }
  load();
})();
