const form = document.querySelector("#controls");
const input = document.querySelector("#points");
const sample = input.value;
const run = document.querySelector("#run");
const error = document.querySelector("#error");
const canvas = document.querySelector("#plot");
const ctx = canvas.getContext("2d");
const showOverlay = document.querySelector("#show-overlay");

let result = null;

function gridStep(units) {
  const unit = 10 ** Math.floor(Math.log10(units));
  return Math.max(1, (units / unit > 5 ? 10 : units / unit > 2 ? 5 : 2) * unit);
}

function drawJarvisOrder(hull, screenX, screenY) {
  ctx.save();
  ctx.setLineDash([]);
  ctx.fillStyle = "#065f46";
  ctx.strokeStyle = "#fff";
  ctx.lineJoin = "round";
  ctx.lineWidth = 1.5;

  // Khép kín vòng khi >= 3 đỉnh, giữ đoạn thẳng hở nếu chỉ có 2 điểm
  const edgeCount = hull.length >= 3 ? hull.length : Math.max(0, hull.length - 1);

  for (let i = 0; i < edgeCount; i++) {
    const [x1, y1] = hull[i];
    const [x2, y2] = hull[(i + 1) % hull.length];
    const ax = screenX(x1);
    const ay = screenY(y1);
    const dx = screenX(x2) - ax;
    const dy = screenY(y2) - ay;
    const length = Math.hypot(dx, dy);

    if (length < 16) continue;

    const ux = dx / length;
    const uy = dy / length;
    // Đặt mũi tên tại 55% chiều dài cạnh để tránh đè lên chấm đỉnh
    const tipX = ax + dx * 0.55;
    const tipY = ay + dy * 0.55;
    const baseX = tipX - ux * 10;
    const baseY = tipY - uy * 10;

    ctx.beginPath();
    ctx.moveTo(tipX, tipY);
    ctx.lineTo(baseX - uy * 5, baseY + ux * 5);
    ctx.lineTo(baseX + uy * 5, baseY - ux * 5);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
  }

  ctx.font = "bold 13px Segoe UI, sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.lineWidth = 3;

  hull.forEach(([x, y], i) => {
    const label = String(i + 1);
    const labelX = screenX(x) + 13;
    const labelY = screenY(y) - 13;
    ctx.strokeText(label, labelX, labelY);
    ctx.fillText(label, labelX, labelY);
  });

  ctx.restore();
}

function draw() {
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  const pixelRatio = window.devicePixelRatio || 1;
  canvas.width = Math.round(width * pixelRatio);
  canvas.height = Math.round(height * pixelRatio);
  ctx.scale(pixelRatio, pixelRatio);

  const points = result?.points ?? [];
  const hull = result?.hull ?? [];
  const xs = points.map(([x]) => x);
  const ys = points.map(([, y]) => y);
  const minX = points.length ? Math.min(...xs) : -1;
  const maxX = points.length ? Math.max(...xs) : 1;
  const minY = points.length ? Math.min(...ys) : -1;
  const maxY = points.length ? Math.max(...ys) : 1;

  const padding = 36;
  const scale = Math.min(
    (width - 2 * padding) / Math.max(2, maxX - minX),
    (height - 2 * padding) / Math.max(2, maxY - minY)
  );
  const centerX = (minX + maxX) / 2;
  const centerY = (minY + maxY) / 2;

  const screenX = x => width / 2 + (x - centerX) * scale;
  // Trục Y toán học hướng lên, trục Y của Canvas hướng xuống
  const screenY = y => height / 2 - (y - centerY) * scale;
  const step = gridStep(55 / scale);

  ctx.font = "11px Segoe UI, sans-serif";
  ctx.fillStyle = "#47665b";
  ctx.lineWidth = 1;

  for (let x = Math.ceil((centerX - (width / 2 - 20) / scale) / step) * step;
       screenX(x) <= width - 18; x += step) {
    ctx.strokeStyle = x === 0 ? "#a1b6ad" : "#dce9e2";
    ctx.beginPath();
    ctx.moveTo(screenX(x), 0);
    ctx.lineTo(screenX(x), height);
    ctx.stroke();
    ctx.fillText(String(x), screenX(x) + 4, height - 8);
  }

  for (let y = Math.ceil((centerY - (height / 2 - 20) / scale) / step) * step;
       screenY(y) >= 14; y += step) {
    ctx.strokeStyle = y === 0 ? "#a1b6ad" : "#dce9e2";
    ctx.beginPath();
    ctx.moveTo(0, screenY(y));
    ctx.lineTo(width, screenY(y));
    ctx.stroke();
    ctx.fillText(String(y), 5, screenY(y) - 4);
  }

  if (hull.length >= 2) {
    ctx.beginPath();
    ctx.moveTo(screenX(hull[0][0]), screenY(hull[0][1]));
    for (const [x, y] of hull.slice(1)) {
      ctx.lineTo(screenX(x), screenY(y));
    }
    if (hull.length >= 3) {
      ctx.closePath();
      ctx.fillStyle = "rgba(8, 119, 94, 0.15)";
      ctx.fill();
    }
    ctx.lineJoin = "round";
    ctx.lineWidth = 2.5;
    ctx.strokeStyle = "#08775e";
    ctx.stroke();
  }

  for (const [group, radius, color] of [[points, 3.5, "#436558"], [hull, 5.5, "#08775e"]]) {
    ctx.fillStyle = color;
    for (const [x, y] of group) {
      ctx.beginPath();
      ctx.arc(screenX(x), screenY(y), radius, 0, 2 * Math.PI);
      ctx.fill();
    }
  }

  // Vẽ lớp overlay sau bao lồi để tia nét đứt tím không bị cạnh xanh che mất
  const overlay = showOverlay.checked ? result?.overlay : null;
  if (overlay) {
    ctx.save();
    ctx.strokeStyle = "#7c3aed";
    ctx.lineWidth = 2;
    ctx.setLineDash([6, 5]);

    for (const [[ax, ay], [bx, by]] of overlay.guideLines) {
      ctx.beginPath();
      ctx.moveTo(screenX(ax), screenY(ay));
      ctx.lineTo(screenX(bx), screenY(by));
      ctx.stroke();
    }

    ctx.setLineDash([]);
    ctx.fillStyle = "#7c3aed";
    ctx.strokeStyle = "#fff";
    ctx.lineWidth = 1.5;

    for (const [x, y] of overlay.highlightedPoints) {
      ctx.beginPath();
      ctx.arc(screenX(x), screenY(y), 7, 0, 2 * Math.PI);
      ctx.fill();
      ctx.stroke();
    }

    ctx.restore();
  }

  if (showOverlay.checked && result?.algorithm === "jarvis") {
    drawJarvisOrder(hull, screenX, screenY);
  }
}

async function compute() {
  if (run.disabled) return;
  run.disabled = true;
  error.textContent = "";

  const formData = new FormData(form);
  const algorithm = formData.get("algorithm");
  const algorithmName = document.querySelector("#algorithm").selectedOptions[0].textContent;

  try {
    const response = await fetch("/api/hull", {
      method: "POST",
      body: new URLSearchParams(formData),
    });
    if (response.status === 413) throw new Error("Dữ liệu vượt giới hạn của demo.");

    const data = await response.json();
    if (!response.ok) throw new Error(data.error);

    // Lưu kèm algorithm của lần chạy này phòng trường hợp user đổi dropdown nhưng chưa bấm Tính
    result = { ...data, algorithm };
    document.querySelector("#point-count").textContent = data.points.length;
    document.querySelector("#hull-count").textContent = data.hull.length;
    document.querySelector("#time").textContent = data.time_ms.toFixed(6);
    document.querySelector("#algorithm-name").textContent = algorithmName;
    document.querySelector("#vertices").textContent = data.hull.map(([x, y]) => `(${x}, ${y})`).join("  →  ");

    draw();
  } catch (err) {
    error.textContent = err.message;
  } finally {
    run.disabled = false;
  }
}

form.addEventListener("submit", event => {
  event.preventDefault();
  compute();
});

document.querySelector("#sample").addEventListener("click", () => {
  input.value = sample;
  compute();
});

showOverlay.addEventListener("change", draw);
new ResizeObserver(draw).observe(canvas);
compute();