"""A read-only guide to the published benchmarks and this platform's workflow."""
import streamlit as st
from page_presentation import apply_methodology_styles

# Each row feeds both the detailed card and the compact reference table.
METRICS = [
    ("Subject Fidelity", "Generation", "Object-level", "Object", "Does the object look correct?",
     "Can you recognize a generated car, pedestrian, or other traffic participant as what it is supposed to be?",
     "A car with a distorted outline may no longer look like a vehicle, even if the street behind it looks convincing.",
     "A believable background cannot make up for a poorly represented traffic participant.",
     "Higher means subjects look more realistic and recognizable. Lower means their identity is harder to distinguish."),
    ("Subject Coherence", "Generation", "Object identity over time", "Object + Time", "Does the same object stay consistent?",
     "Does an individual object keep its appearance as it moves through the video?",
     "Follow a red car for a few frames. It can turn or move into shadow, but it should not change shape or become a van.",
     "Two frames can each contain a plausible car without showing the same car.",
     "Higher means appearance stays more consistent; lower suggests changes in color, shape, or identity."),
    ("Temporal Consistency", "Generation", "Video-level", "Video + Time", "Does the scene evolve smoothly?",
     "Does the whole video move smoothly from one frame to the next?",
     "Look for a car jumping ahead, a flickering road texture, or an object disappearing for no clear reason.",
     "A realistic single frame tells you little about whether the next frame will fit.",
     "Higher means a more stable sequence. Lower suggests more abrupt changes across frames."),
    ("Semantic Consistency", "Generation", "Scene semantics", "Scene + Time", "Does the meaning of the scene remain stable?",
     "Do scene regions keep their meaning over time, even as the camera moves?",
     "The road should remain a road. A sidewalk boundary should not flicker between road and pavement labels.",
     "Smooth motion can hide a change in meaning that matters for understanding a driving scene.",
     "Higher means more stable scene categories and boundaries. Lower suggests less consistent structure."),
    ("Geometric Discrepancy", "Reconstruction", "3D / 4D Geometry", "3D / 4D", "Is the reconstructed geometry close to the reference?",
     "How different is the reconstructed geometry from the reference scene?",
     "A convincing image can still put a car too close to the camera, bend the road incorrectly, or leave an object floating.",
     "Depth errors can be hard to spot from a single camera position.",
     "Lower means smaller geometric error. Higher means a larger difference from the reference geometry."),
    ("Novel-View Quality", "Reconstruction", "Unseen viewpoints", "3D / 4D", "Does the reconstructed world remain believable from new viewpoints?",
     "Does the reconstructed world still look believable from a camera position outside the original view?",
     "Imagine shifting the camera to the left. Cars, roads, and buildings should still make sense from there.",
     "An alternate view can reveal artifacts hidden in the original video.",
     "Higher means better visual quality at unseen viewpoints. Lower suggests more artifacts or unstable appearance."),
]


from shared import load_models, load_data, get_comparable_models
from page_presentation import methodology_card as card, methodology_details as details


def grid(*items):
    return '<div class="mg">' + ''.join(items) + '</div>'


def section(anchor, title, body):
    return f'<section id="guide-{anchor}"><h2>{title}</h2>{body}</section>'


def table(headers, rows):
    return '<table><thead><tr>' + ''.join(f'<th>{h}</th>' for h in headers) + '</tr></thead><tbody>' + ''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table>'


count = len(get_comparable_models(load_data(), load_models()))
hero = f"""<header><div class="eyebrow">EVALUATION METHODOLOGY</div>
<h1>How This Platform Evaluates World Models</h1>
<p>A concise guide to the benchmark metrics, visual evidence, and evaluation workflow used by this platform.</p>
<div class="summary-grid">{''.join(card(value, label) for value,label in [('6','Evaluation Metrics'),('2','Evaluation Areas'),('5 ↑ / 1 ↓','Score Directions'),(str(count),'WorldLens Models')])}</div>
<p class="note">This platform uses a selected WorldLens-compatible evaluation profile rather than the complete WorldLens evaluation suite.</p></header>"""
questions = [METRICS[0][4], 'Does the same object stay consistent over time?', 'Does the whole sequence evolve smoothly?', METRICS[3][4], METRICS[4][4], 'Does the world remain believable from a new viewpoint?']
overview = section('metrics','Metric Overview',table(['Metric','Main Question','Direction'],[(m[0],questions[i],'↓ Lower' if i==4 else '↑ Higher') for i,m in enumerate(METRICS)])+'<p>Select a metric below for a more detailed explanation.</p>')
interpretations = ['Realistic, recognizable traffic participants.', 'Stable object appearance and identity.', 'Smooth frame-to-frame scene evolution.', 'Stable scene categories and boundaries.', 'Smaller error against reference geometry.', 'Believable reconstruction at unseen viewpoints.']
cards=[]
for i,m in enumerate(METRICS):
    name,category,tag,_,_,definition,example,why,reading=m
    badge=f'<div class="badges"><span>{category.upper()}</span><span class="{ "low" if i==4 else ""}">{ "↓ LOWER IS BETTER" if i==4 else "↑ HIGHER IS BETTER"}</span></div>'
    explanation=f'<p><b>What it measures:</b> {definition}</p><p><b>Simple example:</b> {example}</p><p><b>Why it matters:</b> {why}</p><p><b>How to interpret the score:</b> {reading}</p>'
    cards.append(card(name,badge+f'<p>{questions[i]}</p><p>{interpretations[i]}</p>'+details('Learn more',explanation)))
generation=section('generation','Generation',grid(*cards[:4]))
reconstruction=section('reconstruction','Reconstruction',grid(*cards[4:])+'<p class="note">Geometric Discrepancy is the only current platform metric where a lower value is better.</p>')
comparison=section('comparison','How to Read the Comparison',
    '<div class="three-grid">'+card('Raw Benchmark Values','Original WorldLens values · Preserved without modification · Direct metric comparison')+card('Performance Profile','0–100 relative normalization · Visualization only · Five higher-is-better metrics')+card('Recommendation','Rule-based · Metric-specific · No overall winner')+'</div>'+
    details('View normalization details',"""<p><code>Normalized Score = (value − minimum) / (maximum − minimum) × 100</code></p>
<p>The best value in the current benchmark dataset becomes 100 and the lowest becomes 0. Other values are relative to that range. All current benchmark models are eligible. If maximum equals minimum, every model receives 100.</p>
<p>Normalized radar values are visualization values, not WorldLens benchmark scores.</p>
<p>Adding eligible models with new extremes can change radar positions because the normalization range changes. Changing the selected pair does not change that range.</p>
<p>Geometric Discrepancy is excluded from the current radar profile because its direction is opposite to the other five metrics. It remains in raw comparisons and recommendations.</p>""")+
    '<p>Quick Takeaway counts how many of the five Performance Profile dimensions each selected model leads. Equal values are treated as ties. It is a comparison summary, not an overall benchmark ranking.</p>'+
    table(['Priority','Metric','Rule'],[('Subject Fidelity','Subject Fidelity','Higher wins'),('Temporal Stability','Temporal Consistency','Higher wins'),('Novel View','Novel-View Quality','Higher wins'),('Geometric Consistency','Geometric Discrepancy','Lower wins')])+
    '<p>The recommendation system is rule-based, not AI-generated. Equal values produce Tie. The platform intentionally does not declare one overall winner.</p>')
visual=section('visual','Visual Evidence','<div class="three-grid">'+card('SAME SCENE','<code>028a3f3a237e469cb099f6d9c8e7f2f4_gen0</code>')+card('SAME CAMERA','CAM_FRONT')+card('SAME FORMAT','800 × 450 · 16 frames · 1.92 s')+'</div>'+grid(card('Official Visual Comparison','Qualitative inspection of official WorldLens outputs.'),card('Motion Focus','Fixed-coordinate crop used to make local motion and temporal differences easier to inspect.'))+
    '<p class="note">Visual examples are qualitative evidence. Benchmark scores shown elsewhere on the platform are benchmark-wide results and are not calculated from this individual clip.</p>'+
    details('Motion Focus technical details','<p>Fixed crop: left = 320, top = 210, right = 720, bottom = 435.<br>Output: 800 × 450.</p><p>The same crop coordinates are applied to every model. Motion Focus is not object tracking. Small differences in object position across models are part of the generated output, not a change in the crop.</p>'))
stages=[('01 Research','AI-assisted model discovery'),('02 Review','Human review of model information'),('03 Register','Add to Model Library · Needs Evaluation'),('04 Evaluate','Readiness → Plan → Job → Artifact Validation → Executor'),('05 Verify','Validate provenance and results · Independent verification'),('06 Compare','Unlock benchmark comparison')]
lifecycle=section('lifecycle','Evaluation Lifecycle','<div class="three-grid">'+''.join(card(a,b) for a,b in stages)+'</div><p>Existing models with verified compatible WorldLens benchmark data can already be Ready for Comparison.</p>')
boundaries=section('boundaries','What These Statuses Do — and Do Not — Mean',grid(card('AI Research ≠ Benchmark Evaluation','A paper or repository is not a verified result.'),card('Job Completed ≠ Verified Benchmark','Finishing a job does not unlock comparison.'),card('Schema Valid ≠ Trusted Result','Provenance and independent verification are required.'),card('Verified Compatible Result → Comparison Available','Requires ready registry status and compatible verified benchmark data.')))
execution=section('execution','Current Execution Mode',card('Prototype Executor','<div class="badges"><span>PROTOTYPE</span></div><b>No WorldLens GPU Execution</b><p>✓ Evaluation package validation · ✓ Manifest validation · ✓ SHA-256 verification · ✓ Precomputed result ingestion</p><p>○ GPU-based WorldLens execution</p><p>The LocalPrototypeExecutor validates orchestration and artifacts but does not calculate benchmark scores. The PrecomputedExecutor accepts externally produced result bundles and sends them through the existing validation and verification pipeline.</p>'+details('Verification limits','Hashes confirm which bytes were read; they do not establish scientific validity. Result provenance must match the job, and an operator must independently verify the exact bundle. Automated scientific verification of arbitrary external outputs is outside the current scope.')))
scope=section('scope','Current Scope / Next Extensions',grid(card('CURRENT PROTOTYPE',f'<p>✓ {count} WorldLens models · ✓ 6 evaluation metrics<br>✓ Official visual comparison · ✓ Motion Focus<br>✓ AI-assisted research · ✓ Evaluation readiness<br>✓ Evaluation plans · ✓ Evaluation jobs<br>✓ Artifact validation · ✓ Prototype executor<br>✓ Result verification gating</p>'),card('NEXT EXTENSIONS','<p>○ Full WorldLens evaluation dimensions<br>○ GPU-based WorldLens execution<br>○ Action-Following · ○ Downstream Tasks<br>○ Human Preference · ○ Additional scenes<br>○ Additional cameras · ○ Automated evaluation workers</p>'))+'<p>These areas are outside the current prototype scope and remain natural extensions of the platform.</p>')

sources = section("sources", "Official Sources", """
<ul><li><a href="https://openaccess.thecvf.com/content/CVPR2026/html/Liang_WorldLens_Full-Spectrum_Evaluations_of_Driving_World_Models_in_Real_World_CVPR_2026_paper.html">WorldLens CVPR paper</a> — metric definitions and published comparisons.</li>
<li><a href="https://github.com/worldbench/WorldLens">Official WorldLens repository</a> — evaluation toolkit.</li>
<li><a href="https://huggingface.co/spaces/worldbench/WorldLens">Official leaderboard</a> — benchmark results.</li>
<li><a href="https://huggingface.co/datasets/worldbench/videogen">worldbench/videogen</a> — official visual examples.</li></ul>""")

apply_methodology_styles()
st.html('<main class="meth">'+"".join((hero,overview,generation,reconstruction,comparison,visual,lifecycle,boundaries,execution,scope,sources))+"</main>")
