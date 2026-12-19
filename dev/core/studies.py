"""Static articles and interactive exhibits. Only the current article carries its evidence."""
from html import escape
import json
from pathlib import Path

DATA = Path(__file__).parent / 'evidence'


def load(key):
    return json.loads((DATA / (key + '.json')).read_text())


def payload(key, data):
    raw = json.dumps(data, separators=(',', ':')).replace('<', r'\u003c')
    return f'<script type="application/json" id="{key}">{raw}</script>'


IMAGES = load('images')


def image(key, alt, eager=False):
    w, h, paths = IMAGES[key]
    srcset = ', '.join(f'{v} {k}w' for k, v in paths.items())
    mode = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="{paths["640"]}" srcset="{srcset}" sizes="(max-width:820px) 92vw, 56vw" width="{w}" height="{h}" alt="{escape(alt)}" {mode}>'


def figure(key, caption):
    return f'<figure>{image(key,caption)}<figcaption>{caption}</figcaption></figure>'


def gallery(label, entries):
    # Without scripts, all images and their captions remain in reading order.
    buttons = ''
    views = ''
    for i, (key, name, caption, *mark) in enumerate(entries):
        buttons += f'<button type="button" aria-pressed="{str(i==0).lower()}">{name}</button>'
        pointer = ''
        if mark:
            x, y = mark
            pointer = f'<span class="pointer" style="left:{x}%;top:{y}%" aria-hidden="true"></span>'
        views += f'''<figure><div class="photo">{image(key,name+' · '+caption,i==0)}{pointer}</div>
        <figcaption>{caption}</figcaption></figure>'''
    return f'''<div class="gallery" data-gallery>
      <div class="views">{views}</div>
      <div class="picker" hidden><h2 class="instrument">{label}</h2><div role="group" aria-label="{label}">{buttons}</div></div>
    </div>'''


def prose(part, beside=''):
    title,*paras=part
    paragraphs=''.join(f'<p>{escape(t)}</p>' for t in paras)
    return f'<section class="chapter"><div><h2>{title}</h2>{paragraphs}</div>{beside}</section>'


def video(key, poster, caption):
    return f'''<figure class="footage"><video controls playsinline preload="none" aria-label="{caption}"
      poster="{IMAGES[poster][2]['1200']}" src="/core/media/{key}.mp4"></video>
      <figcaption><a href="/core/media/{key}.mp4">Open video ↗</a> {caption}</figcaption></figure>'''


def metric(label, field, value=''):
    return f'<div><dt>{label}</dt><dd data-value="{field}">{value}</dd></div>'


def selector(label, key, values, selected=0):
    options = ''.join(f'<option value="{i}" {"selected" if i==selected else ""}>{escape(str(v))}</option>' for i,v in enumerate(values))
    return f'<label>{label}<select id="{key}">{options}</select></label>'


def marschair(parts):
    assembly=gallery('Follow the load',[
        ('marschair','Assembled','The dark body represents the Fetch Freight base. I designed the attachment around this reference envelope.'),
        ('marschair-exploded','Exploded','The orange tongue sits above the crossmember in this exploded view. The rails transfer load to the base.',78.43,57.47),
        ('fork','Fork detail','The outer tines cradle a chair’s rear legs. The center dock engages a table leg.'),
        ('tongue-section','Section cut','Cutting back the printed socket reveals the 20 × 40 mm aluminum extrusion that carries the bending load.')])
    force='''<div class="force"><h3>Estimated push</h3>
      <p>One arm in a typical pose <b>15–25 N</b></p><div><i style="width:41.67%"></i></div>
      <p>Keep a chair sliding <b>38 N</b></p><div><i style="width:63.33%"></i></div>
      <p>Start a chair moving <b>60 N</b></p><div><i style="width:100%"></i></div>
      <small>The first bar shows the upper estimate for one arm.</small></div>'''
    scene=json.loads((DATA.parents[2]/'data/marsroom-run.json').read_text())
    # Decode run lengths from export_marsroom.py and sample once per simulated second.
    tracks={}
    for name,body in scene['bodies'].items():
        holds=dict(zip(body['holds'][::2],body['holds'][1::2]))
        poses=body['poses']
        series=[]
        for j in range(0,len(poses),3):
            series.extend([poses[j:j+2]]*(1+holds.get(len(series),0)))
        assert len(series)==scene['samples']
        tracks[name]=series[::scene['hz']]
    room=payload('trajectory',dict(tracks=tracks, stages=scene['stages']))
    room+='''<section class="lab map" hidden>
      <h3>One route through the building</h3>
      <svg id="route" viewBox="-5 -5 312 125" role="img" aria-label="Overhead simulation with room outlines, robot trail and furniture positions">
        <path fill="#ebe8de" stroke="#6e706d" stroke-width=".6" d="M0 65H80V78H107V28H202V0H302V80H202V52H131V102H80V115H0Z"/>
        <path id="trail" stroke="#bd4518" fill="none" stroke-width="1.1"/>
        <g id="markers"></g></svg>
      <label>Simulation time <output id="clock"></output><input id="time" type="range" min="0" max="1532" value="168"></label>
      <p>Orange tracks the base. The blue rectangles are tables and the dark dots are chairs. Scrub the run from storage on the left to the conference room on the right.</p>
    </section>'''
    dots=payload('floors',load('floor'))+f'''<div class="lab" hidden><h3>Table position error</h3>
      {selector('Floor','floor',['Both floors','Hard floor','Carpet'])}
      <svg id="dots" viewBox="0 0 440 154" role="img" aria-label="Table errors in millimeters for individual simulations"></svg>
      <dl aria-live="polite">{metric('Runs','runs')}{metric('Median','median')}{metric('Largest','max')}</dl>
      <p>Horizontal position shows error in millimeters. Each dot is one run. The orange line marks the median.</p></div>'''
    return (assembly+prose(parts[0],force)+prose(parts[1],figure('tongue-section','Section through the printed tongue. The metal core runs inside the plastic.'))+
            prose(parts[2],room)+video('marschair-rows','marschair-rows','Room simulation · Two tables and four chairs. Edited at 5× the source replay speed.')+
            prose(parts[3],dots)+prose(parts[4]))


def hopper(parts):
    poses=gallery('Rover configuration',[
        ('hopper-walking','Walking','CAD · The marker locates the spring winder and ratchet on one of the six legs.',67.05,59.37),
        ('hopper-jump_posture','Launch','CAD · The rover crouches to load the leg springs before takeoff.'),
        ('hopper-stowed','Stowed','CAD · The legs fold inward to reduce the footprint.'),
        ('hopper-top','Exploded','CAD · Looking down on the six leg assemblies, separated from the chassis.'),
        ('hopper-drawing-iso','Isometric','Engineering drawing · The same parameters drive the chassis and leg geometry.'),
        ('hopper-drawing-side','Side','Engineering drawing · Side elevation of the walking stance.'),
        ('hopper-drawing-top','Plan','Engineering drawing · The feet form a wide support polygon.')])
    rows=load('sweep')
    sweep=payload('sweep',rows)+f'''<div class="lab" hidden><h3>Compare architectures</h3>
      <p>Choose one of the 105 initial designs. Each row comes from a simulation.</p>
      <div class="selectors">{selector('Legs','legs',[4,6,8],1)}{selector('Battery (Wh)','battery',[150,300,600,1200,2400],2)}{selector('Power units','power',[1,2,3,4,6,8,16],5)}</div>
      <svg id="trade" viewBox="0 0 440 242" role="img" aria-label="Mass against level walking speed across the 105 initial configurations"></svg>
      <small>Blue points passed the initial checks. Gray points failed. The orange ring follows your selection.</small>
      <table><thead><tr><th>Metric</th><th>Your pick</th><th>Final design</th></tr></thead><tbody id="comparison"></tbody></table>
      <p id="verdict" role="status"></p>
      <small>Power units are radioisotope generator modules. Slope is the steepest tested climb. Level speed uses the sweep’s gait.</small></div>'''
    gait=payload('gaits',load('gaits'))+f'''<div class="lab" hidden><h3>Walking trials</h3>
      <div class="selectors">{selector('Gait','gait',['Tripod','Two legs at a time','One leg at a time'])}{selector('Slope','slope',['0°','10°','20°','30°'])}</div>
      <dl aria-live="polite">{metric('Speed','speed')}{metric('Leg energy','energy')}</dl>
      <p>These 12 trials use the six-legged rover. Energy is measured per meter of travel.</p></div>'''
    footage=video('hopper-jump','hopper-jump','Lunar gravity simulation · 2.28 m forward in this run.')
    return (poses+prose(parts[0])+prose(parts[1],sweep)+prose(parts[2],footage)+
        '<div class="slow" hidden>'+selector('Replay speed','speed',['Normal','Half speed','Quarter speed'])+'</div>'+prose(parts[3],gait))


def absolute_zero(parts):
    primary=gallery('At the competition',[
        ('ftc-final','Finished robot','Team 12096 at the field. The wraparound bumper protects the chassis and wheels.'),
        ('ftc-semis','Semifinals','Our team at the Chesapeake championship.'),
        ('ftc-chassis','Bare chassis','CAD · I designed a compact frame machined from ⅛-inch aluminum.')])
    bumper=gallery('Bumper revisions',[
        ('ftc-bumper-v1','First version','CAD · A sculpted side piece that was slow to remount.'),
        ('ftc-bumper-v2','Revised','CAD · The replacement wraps around the chassis.'),
        ('ftc-final','On the robot','Hardware · The blue side piece leaves the two wheels exposed through cutouts.')])
    parts_gallery=gallery('Mechanisms across four seasons',[
        ('ftc-intake-ground','Ground intake','One motor drives a chain of rollers across the width of the intake.'),
        ('ftc-roller','Roller section','The rigid core keeps the shaft aligned. The soft outer layer deforms around the game piece.'),
        ('ftc-intake-2dof','Two-axis intake','An extra axis gives the driver another way to line up the rollers.'),
        ('ftc-intake-ramp','Ramp','I checked the intake and ramp together in Fusion 360 before cutting parts.'),
        ('ftc-slides-dual','Slides','The two-stage extension ends in a 180° servo pivot.'),
        ('ftc-shooter','Turret','The flywheel and hood rotate independently of the chassis.')])
    return (primary+prose(parts[0],bumper)+prose(parts[1])+parts_gallery+prose(parts[2],figure('ftc-shooter','Turret and flywheel shooter · CAD'))+
            prose(parts[3],figure('ftc-semis','Field setup with Team 12096 at the Chesapeake championship.'))+prose(parts[4]))


def stereo(parts):
    scenes=load('stereo')
    chooser=selector('Instruction','scene',[s['instruction'] for s in scenes])
    cameras=''
    for side in ('left','right'):
        cameras+=f'''<figure><div class="camera">{image('so101-8-'+side,side.title()+' camera in the simulated scene',True)}
        <span class="truth"></span><span class="prediction"></span></div><figcaption>{side.title()} camera</figcaption></figure>'''
    panel=payload('scenes',scenes)+f'''<section class="stereo lab" hidden>
      <div class="scene-head">{chooser}<div><label><input type="checkbox" id="show-model" checked> Prediction</label>
      <label><input type="checkbox" id="show-target" checked> Target</label></div></div>
      <p id="prompt">“{escape(scenes[0]['instruction'])}”</p>
      <small>Left and right follow the robot’s perspective. It faces the cameras.</small>
      <div class="pair">{cameras}</div>
      <div role="status"><dl>{metric('Left pixel (x, y)','pixel')}{metric('Disparity','disparity')}{metric('Depth','depth')}{metric('3D error','error')}</dl>
      <p id="result"></p></div>
      <details><summary>Inspect the geometry and joint angles</summary>
      <p>With a 75 mm camera baseline and a focal length of 415.69 pixels, depth equals 75 × 415.69 divided by disparity. I reprojected the archived 3D estimate into the right camera to recover the corresponding pixel and disparity.</p>
      <dl>{metric('Estimate · x, y, z (mm)','estimate')}{metric('Target · x, y, z (mm)','target')}</dl>
      <p>The coordinates are relative to the arm base. I ran a separate inverse kinematics check to find a joint configuration for each predicted point.</p>
      <dl>{''.join(metric(t,'q'+str(i)) for i,t in enumerate(['Shoulder pan','Shoulder lift','Elbow','Wrist flex','Wrist roll']))}</dl>
      <p id="ik"></p></details>
      <small>Five recorded predictions from training seed 31 with regenerated MuJoCo views. The white rings mark the requested object’s top center. Orange dots show the model’s estimate.</small></section>
'''
    bar='''<div class="force"><h3>Within 20 mm of the target</h3>'''
    for name,num in [('Familiar · Run 1',93.7),('Familiar · Run 2',91.7),('Unfamiliar · Run 1',69.4),('Unfamiliar · Run 2',66.2)]:
        bar+=f'<p>{name}<b>{num}%</b></p><div><i style="width:{num}%"></i></div>'
    return panel+prose(parts[0],figure('armsim-scene','A simulated tabletop from the original training environment.'))+prose(parts[1],video('so101','so101','Two archived predictions, a hit and a miss.'))+prose(parts[2],bar+'</div>')+prose(parts[3])


def tujora(parts):
    run = load('bark')
    tests = [
        ('Pivot', 'How far can the shaft tilt?', f"{run['pitch']}°", 'pitch range',
         f"Bark found a pose in {run['found']:,} of {run['directions']:,} directions. The orange arc shows the range in one plane.",
         'Shaft pitch', -90, 90, 2, 36, '°'),
        ('Insertion', 'How deep can the tip go?', f"{run['depth']:.1f} mm", 'maximum common depth',
         f"The tip could travel from the pivot to this depth in all {run['standard']:,} directions within {run['halfAngle']:g}° of vertical.",
         'Depth along shaft', 0, run['depth'], .125, 160, ' mm'),
        ('Workspace', 'Where can the tip reach?', f"{run['volume']:,} cm³", 'tip workspace',
         'Bark adds up the volume along each sampled direction with the wrist straight. Rotate the map to see the outer boundary.',
         'Viewing angle', 0, 360, 1, 32, '°'),
    ]
    buttons, panels = '', ''
    for i, (name, title, result, metric, detail, label, low, high, step, initial, unit) in enumerate(tests):
        buttons += f'<button aria-pressed="{str(i==0).lower()}" aria-controls="test-{i}">{name}</button>'
        panels += f'''<div id="test-{i}" class="test" {'' if i==0 else 'hidden'}>
          <h2 class="instrument">{title}</h2>
          <p><strong>{result}</strong> {metric}</p><p>{detail}</p>
          <label for="scan-{i}">{label} <output for="scan-{i}">{initial}{unit}</output></label>
          <input type="range" min="{low}" max="{high}" value="{initial}" step="{step}" id="scan-{i}" data-unit="{unit}">
        </div>'''
    stage = f'''{payload("bark-run",run)}
    <section class="kinematics lab" aria-label="Bark benchmark replay" hidden>
      <figure>
        <figcaption>Bark / MuJoCo <span>Generic robot · Simulation</span></figcaption>
        <canvas width="1280" height="800" role="img" aria-label="Reach map"></canvas>
        <div id="pose"></div>
      </figure>
      <div>
        <div class="toolbar" role="group" aria-label="Benchmark test">{buttons}</div>
        {panels}
        <div class="actions"><button id="play-scan">Play sweep</button><button id="reset">Reset</button></div>
      </div>
    </section>
    <noscript><img width="640" height="400" src="/core/media/bark-640.webp" alt="Simulated shaft and map of reachable directions"><p>Bark found poses for {run['found']:,} of {run['directions']:,} directions. Pitch range was {run['pitch']}°, common insertion depth was {run['depth']:.1f} mm and tip workspace was {run['volume']:,} cm³.</p></noscript>
    <p class="note">Bark {run['version']} · Generic robot {run['model']}. This replay uses simulated results. Gray dots mark directions where the search didn’t find a pose. These results haven’t been validated on hardware.</p>'''
    example = '''<div class="measures">
      <h3>Inside one arm model</h3>
      <dl>
        <div><dt>Structure</dt><dd>8 joints<span>From the patent’s example arm</span></dd></div>
        <div><dt>Documented</dt><dd>−5° to 180° of elbow rotation<span>Joint 4 in one example design</span></dd></div>
        <div><dt>Estimated</dt><dd>400 mm from shoulder to elbow<span>Our assumption for the model</span></dd></div>
      </dl>
      <small><a href="https://patents.google.com/patent/US11999062B2/en">CMR Surgical · US 11,999,062 B2 ↗</a> describes an example arm. The patent doesn’t identify a specific production robot.</small>
    </div>'''
    return stage + prose(parts[0]) + prose(parts[1], example) + prose(parts[2]) + prose(parts[3])


def vortex(parts):
    diagram='''<section class="lab wind" hidden>
      <div class="toolbar" role="group" aria-label="Experiment setup">
      <button aria-pressed="false">Cylinder only</button><button aria-pressed="false">Fin only</button><button aria-pressed="true">Both</button></div>
      <svg role="img" aria-label="Plan view of airflow moving right past the selected parts" viewBox="0 0 800 304">
        <defs>
          <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
            <path d="M0 0L10 5 0 10Z" fill="#bb4018"/>
          </marker>
          <g id="windrow" stroke="#255c90" fill="none" stroke-width="2"><path d="M36 0H140M126 -8L140 0 126 8"/></g>
          <g id="eddy"><path d="M-42 0 C-24 -49 45 -36 33 3 S-25 32 -18 2 Q-12 -15 7 -3" stroke="#245b8c" stroke-width="3" fill="none"/></g>
        </defs>
        <use href="#windrow" y="61"/><use href="#windrow" y="103"/><use href="#windrow" y="145"/><use href="#windrow" y="187"/>
        <g id="cylinder"><circle cx="230" cy="124" r="53" fill="#292c2d"/>
          <g id="wake" opacity=".72"><use href="#eddy" x="350" y="84"/><use href="#eddy" transform="translate(455 161) scale(1 -1)"/><use href="#eddy" x="564" y="84"/><use href="#eddy" transform="translate(686 161) scale(1 -1)"/></g>
        </g>
        <g id="fin"><path d="M494 124C494 102 566 103 758 124C566 145 494 146 494 124Z" fill="#bb4018"/><circle cx="540" cy="124" r="6" fill="#fff"/></g>
        <path d="M40 254H760" stroke="#787569" stroke-width="2"/><path id="travel" stroke="#bb4018" stroke-width="6" marker-end="url(#arrow)"/>
        <circle cx="400" cy="254" r="9" fill="#272724"/>
      </svg>
      <h2 class="instrument" id="observed" aria-live="polite"></h2><p>Air flows right. The lower arrow shows carriage motion or push against the stop. The wake and fin motion are schematic.</p>
      <button id="animate" type="button" aria-pressed="false">Animate airflow</button>
    </section>'''
    return f'''<figure class="rig">{image('vortex-rig','The test carriage with the printed fin, cylinder, rail and blower',True)}
      <figcaption>Figure 1 · In this photo the air moves from right to left, from the blower toward the fin.</figcaption>
      <details><summary>Identify the parts</summary>
        <ol type="A"><li>Level pegboard</li><li>MGN7 rail</li><li>Load cell interface</li><li>3D-printed fin</li><li>Load cell</li><li>Cylinder</li><li>Circular fan</li><li>Blower stand</li><li>Leaf blower</li><li>Foam blocks</li></ol>
      </details></figure>'''+prose(parts[0])+prose(parts[1])+diagram+prose(parts[2])+prose(parts[3],'<a class="publication" href="/paper.pdf">Read the IEEE EngiTek paper (PDF) ↗</a>')


BUILDERS = {'marschair':marschair,'tujora':tujora,'absolute-zero':absolute_zero,
            'hopper':hopper,'so-101':stereo,'vortex':vortex}


def website_link(project):
    domain = escape(project.get('website', ''))
    return f'<a class="text-link" href="https://{domain}/">Visit {domain} ↗</a>' if domain else ''


def render(page, work):
    for key, build in BUILDERS.items():
        project = work[key]
        story = load(key)
        following = list(BUILDERS)[(list(BUILDERS).index(key)+1) % len(BUILDERS)]
        progress = ''
        if project.get('progress'):
            facts = ''.join(f'<li><strong>{escape(n)}</strong> {escape(label)}</li>'
                            for n, label in project['progress'])
            progress = f'<ul class="progress" aria-label="Company progress">{facts}</ul>'
        body = f'''<article class="study">
        <div class="back"><a href="/projects/#{key}">← Projects</a> <span>{project['name']}</span></div>
        <div class="lead"><h1>{escape(story['title'])}</h1><div>
        <div class="role">{escape(project['role'])}{' · ' + website_link(project) if project.get('website') else ''}</div><p>{escape(project['lead'])}</p>{progress}</div></div>
        {build(story['parts'])}
        <a class="following" href="/work/{following}/"><span>Next project</span><strong>{work[following]['name']} ↗</strong></a>
        </article>'''
        page('work/'+key,project.get('page_title',project['name']),project['lead'],body)
