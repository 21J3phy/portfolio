// Only the current study provides data. The articles and footage also work without scripts.
// Reserve the enhanced layout only when this file actually arrives. If it fails
// to load, the static gallery and prose remain available without JavaScript.
document.documentElement.classList.add('preparing-study');
document.addEventListener('DOMContentLoaded', () => {
  try {
    initStudy();
  } finally {
    document.documentElement.classList.remove('preparing-study');
  }
});

function initStudy() {
  const byId = id => document.getElementById(id);
  const read = id => JSON.parse(byId(id).textContent);
  const value = (name, text) => {
    document.querySelector('[data-value="' + name + '"]').textContent = text;
  };
  const number = id => Number(byId(id).value);
  const choice = id => byId(id).selectedOptions[0].text;
  function bind(ids, update) {
    ids.forEach(id => byId(id).addEventListener('input', update));
    update();
  }
  function switches(root, select) {
    const buttons = [...root.querySelectorAll('button')];
    buttons.forEach((b, i) => b.addEventListener('click', () => {
      buttons.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      select(i);
    }));
  }
  for (const gallery of document.querySelectorAll('[data-gallery]')) {
    const views = [...gallery.querySelectorAll('figure')];
    const select = index => views.forEach((f, i) => { f.hidden = index !== i; });
    gallery.querySelector('.views').setAttribute('aria-live', 'polite');
    switches(gallery, select);
    select(0);
    gallery.querySelector('.picker').hidden = false;
  }

  function room() {
    const {tracks, stages} = read('trajectory');
    const robot = tracks.robot;
    const point = ([x,y]) => [x / 100, 115 - y / 100];
    byId('time').max = robot.length - 1;
    bind(['time'], () => {
      const t = number('time');
      const stage = stages.filter(([time]) => time <= t + .01).pop()[1];
      byId('clock').textContent = Math.floor(t / 60) + ':' + String(t % 60).padStart(2,'0') +
        ' · ' + stage.replace(/(table|chair)(\d):/, '$1 $2 · ');
      byId('trail').setAttribute('d', 'M' + robot.slice(0,t+1).map(point).join('L'));
      byId('markers').innerHTML = Object.entries(tracks).map(([name,path]) => {
        const [x,y] = point(path[t]);
        if (name.startsWith('table')) return '<rect x="'+(x-7)+'" y="'+(y-4)+'" width="14" height="8" fill="#416589"/>';
        return '<circle cx="'+x+'" cy="'+y+'" r="'+(name==='robot'?4:2.4)+'" stroke="#fff" fill="'+(name==='robot'?'#c64210':'#272822')+'"/>';
      }).join('');
    });
    const data = read('floors');
    bind(['floor'], () => {
      const filter = ['', 'hard', 'carpet'][number('floor')];
      const rows = data.filter(d=>!filter || d.floor===filter).sort((a,b)=>a.table_error_mm-b.table_error_mm);
      const errors = rows.map(d=>d.table_error_mm);
      const median = (errors[rows.length/2]+errors[rows.length/2-1])/2;
      const x = v => 20 + 100*v;
      const levels = [];
      const dots = rows.map(({floor,seed,table_error_mm:mm}) => {
        let i = 0;
        while (levels[i] !== undefined && x(mm)-levels[i] < 9) i++;
        levels[i] = x(mm);
        return '<circle r="3.8" cx="'+x(mm)+'" cy="'+(117-i*9)+'" fill="'+(floor==='hard'?'#234d7d':'#6288aa')+'"><title>Run '+seed+' · '+floor+' · '+mm.toFixed(2)+' mm</title></circle>';
      }).join('');
      byId('dots').innerHTML = [0,1,2,3,4].map(v=>'<path d="M'+x(v)+' 7V126" stroke="#ceccc3"/><text x="'+x(v)+'" y="145" text-anchor="middle" font-size="13">'+v+'</text>').join('') +
        dots+'<path d="M'+x(median)+' 6V125" stroke="#bf4014" stroke-width="2"/>';
      value('runs',rows.length);
      value('median',median.toFixed(2)+' mm');
      value('max',Math.max(...errors).toFixed(2)+' mm');
    });
  }

  function rover() {
    const rows = read('sweep');
    const find = (l,b,r) => rows.find(row => row[0]===l && row[1]===b && row[2]===r);
    const reference = find(6,600,8);
    // Fixed axes let visitors compare a pick with the entire sweep.
    const position = row => 'cx="' + (54+(row[3]-120)*2.04) + '" cy="' + (195-(row[5]-.15)*455) + '"';
    byId('trade').innerHTML = '<text x="10" y="18">Level speed (m/s)</text>' +
      [.2,.3,.4,.5].map(v=> {
        const y=195-(v-.15)*455;
        return '<path d="M54 '+y+'H424" stroke="#cecac0"/><text x="10" y="'+(y+5)+'">'+v+'</text>';
      }).join('') +
      [140,180,220,260,300].map(v=>'<text x="'+(54+(v-120)*2.04)+'" y="211" text-anchor="middle">'+v+'</text>').join('') +
      '<text x="232" y="236" text-anchor="middle">Mass (kg)</text>' +
      rows.map(r=>'<circle '+position(r)+' r="3.7" fill="'+(r[7]?'#99978f':'#1c537b')+'"/>').join('') +
      '<circle id="chosen" fill="none" stroke="#b63912" stroke-width="3" r="9"/>';
    bind(['legs','battery','power'], () => {
      const row = find(...['legs','battery','power'].map(id=>Number(choice(id))));
      const chosen=byId('chosen');
      chosen.setAttribute('cx',54+(row[3]-120)*2.04);
      chosen.setAttribute('cy',195-(row[5]-.15)*455);
      byId('comparison').innerHTML = ['Mass (kg)','Jump (m)','Level speed (m/s)','Slope (°)'].map((label,i)=>
        '<tr><th scope="row">'+label+'</th><td>'+row[i+3]+'</td><td>'+reference[i+3]+'</td></tr>').join('');
      byId('verdict').textContent = row === reference ? 'Selected configuration · Meets the sweep criteria.' :
        row[7] ? 'Rejected · '+row[7]+'.' : 'Meets the initial sweep criteria.';
    });
    const gaits = read('gaits');
    bind(['gait','slope'], () => {
      const g = gaits[number('slope')*3+number('gait')];
      value('speed',g.speed_m_s.toFixed(3)+' m/s');
      value('energy',g.energy_J_m+' J/m');
    });
    const video = document.querySelector('.footage video');
    const slow = document.querySelector('.slow');
    video.after(slow);
    slow.hidden=false;
    bind(['speed'],()=>{ video.defaultPlaybackRate = video.playbackRate = [1,.5,.25][number('speed')]; });
  }

  function stereo() {
    const samples = read('scenes');
    bind(['scene','show-target','show-model'], () => {
      const r = samples[number('scene')];
      byId('prompt').textContent = '“'+r.instruction+'”';
      document.querySelectorAll('.camera').forEach((frame,i)=>{
        const side = i ? 'right':'left';
        const img = frame.querySelector('img');
        img.removeAttribute('srcset');
        img.src = img.src.replace(/so101-\d+-/, 'so101-'+r.id+'-');
        img.alt = side+' view · '+r.instruction;
        function mark(selector, xy, control) {
          const el = frame.querySelector(selector);
          el.style.left = xy[0]/6.4+'%';
          el.style.top = xy[1]/4.8+'%';
          el.hidden = !byId(control).checked;
        }
        mark('.prediction',r[side],'show-model');
        mark('.truth',r['true_uv_'+side],'show-target');
      });
      value('pixel',r.pred_uv_left.map(v=>v.toFixed(1)).join(', '));
      value('disparity',(r.left[0]-r.right[0]).toFixed(2)+' px');
      value('depth',r.depth.toFixed(1)+' mm');
      value('error',r.error_mm.toFixed(1)+' mm');
      byId('result').textContent = r.error_mm<=20 ? 'Inside the 20 mm tolerance.' :
        'Outside the 20 mm tolerance. The model picked the green cylinder instead of the purple one.';
      const mm = a => a.map(v=>(v*1000).toFixed(1)).join(', ');
      value('estimate',mm(r.pred_xyz_base));
      value('target',mm(r.true_xyz_base));
      r.joints.forEach((angle,i)=>value('q'+i,angle.toFixed(1)+'°'));
      byId('ik').textContent = (r.reached?'Position solved within 1 mm of the estimate.':'No solution within tolerance.')+
        ' The approach is '+r.tilt.toFixed(1)+'° from vertical. This calculation checks joint limits only. It does not test a collision-free path or physical reach.';
    });
  }

  function bark() {
    const run = read('bark-run');
    const stage = document.querySelector('.kinematics');
    const canvas = stage.querySelector('canvas'), ctx = canvas.getContext('2d');
    const panels = [...stage.querySelectorAll('.test')];
    const play = byId('play-scan');
    const deg = Math.PI / 180;
    const origin = [320, 122], radius = 250;
    let mode, input, frame;

    // Bark orders directions by increasing tilt, then azimuth, with a single axial sample.
    const samples = [[0,0,1,true]];
    run.rings.forEach((row,i) => {
      const t = (i+1)*run.tiltStep*deg;
      [...row].forEach((bit,j) => {
        const a = j*run.azimuthStep*deg;
        samples.push([Math.sin(t)*Math.cos(a), Math.sin(t)*Math.sin(a), Math.cos(t), bit==='1']);
      });
    });
    function line(a,b,color,width=1) {
      ctx.strokeStyle=color; ctx.lineWidth=width;
      ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...b); ctx.stroke();
    }
    function dot(x,y,r,color) {
      ctx.fillStyle=color;
      ctx.beginPath(); ctx.arc(x,y,r,0,2*Math.PI); ctx.fill();
    }
    function draw() {
      const v = Number(input.value);
      const formatted = (mode===1 ? v.toFixed(1) : v)+input.dataset.unit;
      panels[mode].querySelector('output').textContent = formatted;
      const angle = (mode===2 ? v : 18)*deg;
      const ca = Math.cos(angle), sa = Math.sin(angle);
      const project = (x,y,z,r=radius) => [
        origin[0]+r*(x*ca-y*sa), origin[1]+r*(.95*z+.312*(x*sa+y*ca))
      ];
      ctx.setTransform(2,0,0,2,0,0);
      ctx.fillStyle='#0b131d'; ctx.fillRect(0,0,640,400);
      for(let i=-6;i<=6;i++){
        const n=i/5;
        line(project(n,-1.2,0),project(n,1.2,0),'#1e3043',.75);
        line(project(-1.2,n,0),project(1.2,n,0),'#1e3043',.75);
      }
      const depth = mode===1 ? v/run.depth : 1;
      const last = mode===1 ? run.halfAngle : 90;
      for(let j=0;j<360;j+=30){
        const a = j*deg;
        for(let t=last;t>0;t-=run.tiltStep){
          if(run.rings[t/run.tiltStep-1][j/run.azimuthStep]==='1'){
            line(origin,project(Math.sin(t*deg)*Math.cos(a),Math.sin(t*deg)*Math.sin(a),Math.cos(t*deg)),'#34577a');
            break;
          }
        }
      }
      // Plot simulated directions. The insertion view isolates the 30° test cone.
      for(const [x,y,z,found] of samples){
        if(mode===1 && z<Math.cos(last*deg)) continue;
        const front = x*sa+y*ca;
        const [px,py] = project(x,y,z);
        if(mode===1 || !found){
          dot(px,py,1.2,found?'#315786':'#536172');
          if(!found) continue;
        }
        const color=front>.25?'#90d9ff':front<-.25?'#326bb6':'#539ef2';
        dot(...project(x,y,z,depth*radius),1.65,color);
      }
      const pitch = mode===0 ? v : 24;
      const pose = t => project(Math.sin(t*deg),0,Math.cos(t*deg));
      const found = pitch===0 || run.rings[Math.abs(pitch)/run.tiltStep-1][pitch<0?180/run.azimuthStep:0]==='1';
      if(mode===0){
        for(let t=-run.pitch/2;t<run.pitch/2;t+=run.tiltStep)
          line(pose(t),pose(t+run.tiltStep),'#ff915c',3);
      }
      if(mode!==2){
        const end = pose(pitch);
        ctx.save(); ctx.translate(...origin);
        ctx.rotate(-Math.atan2(end[0]-origin[0], end[1]-origin[1]));
        const len = Math.hypot(end[0]-origin[0],end[1]-origin[1]);
        if(found){
          const metal=ctx.createLinearGradient(-14,0,14,0);
          ['#567085','#c1d1df','#fcfcfc','#b9cddd','#496380'].forEach((c,i)=>metal.addColorStop(i/4,c));
          line([0,-65],[0,len*depth],'#183555',10);
          line([0,-65],[0,len*depth],'#d8ecff',6);
          ctx.fillStyle=metal; ctx.fillRect(-14,-112,28,69);
          ctx.fillStyle='#ff8850'; ctx.fillRect(-14,-64,28,6);
          ctx.fillStyle='#3b5063'; ctx.fillRect(-14,-52,28,3);
        } else {
          ctx.setLineDash([6,5]);
          line([0,0],[0,len],'#ffd2b9',2);
        }
        dot(0,len*depth,9,'#ff7845'); dot(0,len*depth,4,'#fff');
        ctx.restore();
      }
      dot(...origin,10,'#fff'); dot(...origin,7,'#0b131d'); dot(...origin,4,'#ff895a');
      const state = mode===0 ? (found?'Pose found':'No pose found') + ' at '+formatted+' pitch' :
        mode===1 ? 'Tip depth · '+formatted : 'Workspace · '+formatted+' view';
      byId('pose').textContent = state;
      input.setAttribute('aria-valuetext',state);
      canvas.setAttribute('aria-label','Generic robot simulation. '+state);
    }
    function pause(){
      cancelAnimationFrame(frame); frame=null;
      play.textContent=mode===2?'Rotate map':'Play sweep';
    }
    function select(i){
      panels.forEach((p,j)=>p.hidden=j!==i);
      mode=i; input=panels[i].querySelector('input');
      pause(); draw();
    }
    switches(stage.querySelector('.toolbar'),select);
    stage.addEventListener('input',()=>{pause();draw()});
    byId('reset').onclick=()=>{pause();input.value=input.defaultValue;draw()};
    play.onclick=()=>{
      if(frame) return pause();
      const start=performance.now(), min=Number(input.min), range=input.max-min;
      const pos=(input.value-min)/range;
      const offset=mode===2 ? pos : Math.acos(1-2*pos)/(2*Math.PI);
      function tick(now){
        const t=(now-start)/8000+offset;
        input.value=min+range*(mode===2 ? t%1 : (1-Math.cos(2*Math.PI*t))/2);
        draw(); frame=requestAnimationFrame(tick);
      }
      play.textContent='Pause'; frame=requestAnimationFrame(tick);
    };
    select(0);
  }

  function wind() {
    const panel = document.querySelector('.wind');
    function setup(i) {
      byId('cylinder').style.display = i===1?'none':'';
      byId('fin').style.display = i===0?'none':'';
      byId('travel').setAttribute('d',['','M400 254H580','M400 254H220'][i]);
      panel.dataset.both = String(i===2);
      byId('observed').textContent = ['The carriage stayed still.','The fin moved 20 cm downwind.','The carriage pushed into the wind.'][i];
    }
    switches(panel.querySelector('.toolbar'),setup);
    setup(2);
    byId('animate').onclick = event => {
      const on = panel.classList.toggle('running');
      event.target.setAttribute('aria-pressed',String(on));
      event.target.textContent = on ? 'Pause airflow' : 'Animate airflow';
    };
  }
  const start = {'work/marschair':room,'work/hopper':rover,'work/so-101':stereo,'work/tujora':bark,'work/vortex':wind};
  start[document.body.dataset.page]?.();
  document.querySelectorAll('.lab').forEach(el=>el.hidden=false);
}
