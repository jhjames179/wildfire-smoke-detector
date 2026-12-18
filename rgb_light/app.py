import streamlit as st

st.set_page_config(page_title="RGB와 단색광 비교", page_icon="🌈", layout="centered")
st.title("RGB 혼합광과 가시광선 스펙트럼 비교")
st.caption("RGB 세기를 바꾸고, 혼합광의 빛깔을 가시광선 스펙트럼과 비교해 보세요.")

COMPONENT_HTML = """
<div class="wrap">
  <section class="panel">
    <h2>빛의 분포 비교</h2>
    <div class="bar-heading"><strong>RGB 혼합광</strong><span id="rgbText"></span></div>
    <div id="mixture" class="light-bar" aria-label="RGB 혼합광 색"></div>
    <div class="bar-heading mono-heading"><strong>스펙트럼 위 RGB 광원</strong><span>세기 분포 개념도</span></div>
    <canvas id="rgbSpectrum" width="800" height="56" aria-label="파장 위치별 RGB 광원 분포"></canvas>
    <div class="bar-heading mono-heading"><strong>가시광선 스펙트럼</strong><span>약 380–700 nm</span></div>
    <canvas id="spectrum" width="800" height="90" aria-label="가시광선 스펙트럼"></canvas>
    <div class="wavelength-axis"><span>380 nm</span><span>460 nm</span><span>540 nm</span><span>620 nm</span><span>700 nm</span></div>
    <div class="note">위는 RGB를 합친 색, 가운데는 파장 위치별 RGB 광원 세기의 개념도, 아래는 가시광선 스펙트럼입니다.</div>
  </section>
</div>
"""

COMPONENT_CSS = """
* { box-sizing: border-box; }
.wrap { color: var(--st-text-color, #fff); font-family: Arial, sans-serif; }
.panel { background: var(--st-secondary-background-color, #1f2937); padding: 18px; border-radius: 14px; margin-bottom: 14px; }
h2 { font-size: 18px; margin: 0 0 16px; }
.bar-heading { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; margin: 8px 0; font-variant-numeric: tabular-nums; }
.mono-heading { margin-top: 20px; }
.light-bar { width: 100%; height: 62px; border: 2px solid #64748b; border-radius: 7px; }
canvas { width: 100%; height: 90px; display: block; border-radius: 7px; background: #080d18; }
#rgbSpectrum { height: 56px; }
#spectrum { height: 90px; }
.wavelength-axis { display: flex; justify-content: space-between; color: #cbd5e1; font-size: 12px; margin-top: 5px; }
.note { margin-top: 14px; color: #cbd5e1; font-size: 13px; line-height: 1.5; }
@media (max-width: 500px) { .panel { padding: 13px; } .light-bar { height: 52px; } #rgbSpectrum { height: 48px; } #spectrum { height: 76px; } .bar-heading { font-size: 13px; } }
"""

COMPONENT_JS = """
function waveColor(w) {
  let r = 0, g = 0, b = 0;
  if (w < 440) { r = -(w - 440) / 60; b = 1; }
  else if (w < 490) { g = (w - 440) / 50; b = 1; }
  else if (w < 510) { g = 1; b = -(w - 510) / 20; }
  else if (w < 580) { r = (w - 510) / 70; g = 1; }
  else if (w < 645) { r = 1; g = -(w - 645) / 65; }
  else { r = 1; }
  let f = 1;
  if (w < 420) f = .3 + .7 * (w - 380) / 40;
  if (w > 645) f = .3 + .7 * (700 - w) / 55;
  return [r, g, b].map(v => Math.round(255 * Math.pow(Math.max(0, v * f), .8)));
}

export default function(component) {
  const { data, parentElement } = component;
  const mixture = parentElement.querySelector("#mixture");
  const rgbSpectrum = parentElement.querySelector("#rgbSpectrum");
  const rgbText = parentElement.querySelector("#rgbText");
  const canvas = parentElement.querySelector("#spectrum");
  const rgb = data.rgb || [255, 0, 0];
  rgbText.textContent = `RGB(${rgb[0]}, ${rgb[1]}, ${rgb[2]})`;
  mixture.style.backgroundColor = `rgb(${rgb[0]}, ${rgb[1]}, ${rgb[2]})`;

  const rgbCtx = rgbSpectrum.getContext("2d");
  const rgbPixels = rgbCtx.createImageData(rgbSpectrum.width, rgbSpectrum.height);
  const peaks = [650, 535, 455];
  const widths = [20, 24, 20];
  for (let x = 0; x < rgbSpectrum.width; x++) {
    const w = 380 + x / (rgbSpectrum.width - 1) * 320;
    const color = peaks.map((peak, i) => Math.round(rgb[i] * Math.exp(-0.5 * Math.pow((w - peak) / widths[i], 2))));
    for (let y = 0; y < rgbSpectrum.height; y++) {
      const offset = (y * rgbSpectrum.width + x) * 4;
      rgbPixels.data[offset] = color[0];
      rgbPixels.data[offset + 1] = color[1];
      rgbPixels.data[offset + 2] = color[2];
      rgbPixels.data[offset + 3] = 255;
    }
  }
  rgbCtx.putImageData(rgbPixels, 0, 0);

  const ctx = canvas.getContext("2d");
  const grad = ctx.createLinearGradient(0, 0, canvas.width, 0);
  for (let w = 380; w <= 700; w += 2) {
    const color = waveColor(w);
    grad.addColorStop((w - 380) / 320, `rgb(${color[0]}, ${color[1]}, ${color[2]})`);
  }
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, canvas.width, canvas.height);
}
"""

color_spectrum = st.components.v2.component(
    "rgb_monochromatic_spectrum",
    html=COMPONENT_HTML,
    css=COMPONENT_CSS,
    js=COMPONENT_JS,
)

st.subheader("RGB 값 조절")
r_col, g_col, b_col = st.columns(3)
with r_col:
    red = st.slider("R", 0, 255, 255, key="rgb_red")
with g_col:
    green = st.slider("G", 0, 255, 0, key="rgb_green")
with b_col:
    blue = st.slider("B", 0, 255, 0, key="rgb_blue")

color_spectrum(
    key="rgb_spectrum_component",
    data={"rgb": [red, green, blue]},
    width="stretch",
    height=490,
)

