const $ = s => document.querySelector(s);
const url = $("#url"), msg = $("#message"), jobsBox = $("#jobs");

$("#clear").onclick = () => { url.value = ""; msg.textContent = ""; };
$("#paste").onclick = async () => {
  try { url.value = await navigator.clipboard.readText(); msg.textContent = "Link pasted."; }
  catch { msg.textContent = "Clipboard permission denied. Paste the link manually."; }
};

document.querySelectorAll(".platform").forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll(".platform").forEach(x => x.classList.remove("selected"));
    btn.classList.add("selected");
  };
});

$("#download").onclick = async () => {
  const link = url.value.trim();
  if (!link) { msg.textContent = "Please paste a video link."; return; }

  $("#download").disabled = true;
  msg.textContent = "Adding download to queue...";
  try {
    const r = await fetch("/api/download", {
      method:"POST",
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify({
        url:link,
        format:$("#format").value,
        quality:$("#quality").value
      })
    });
    const data = await r.json();
    if (!r.ok) throw new Error(data.detail || "Unable to create job");
    msg.textContent = `${data.platform} detected. Download started.`;
    url.value = "";
    refresh();
  } catch(e) {
    msg.textContent = "Error: " + e.message;
  } finally {
    $("#download").disabled = false;
  }
};

async function refresh(){
  const r = await fetch("/api/jobs");
  const jobs = await r.json();
  const active = jobs.filter(j => j.status === "queued" || j.status === "downloading").length;
  $("#queueCount").textContent = active;
  $("#statQueue").textContent = active;
  $("#activeLabel").textContent = `${active} active`;

  if (!jobs.length) {
    jobsBox.innerHTML = '<div class="empty">No downloads yet</div>';
    return;
  }

  jobsBox.innerHTML = jobs.slice(0,12).map(j => {
    const status = j.status === "completed" ? "✓ Completed" :
                   j.status === "error" ? "✕ Error" :
                   `${Math.round(j.progress || 0)}%`;
    const action = j.status === "completed"
      ? `<a href="/api/files/${j.id}" style="color:#4de6ff;text-decoration:none">Download file</a>`
      : "";
    return `<div class="job">
      <div class="jobtop"><div class="jobname">${escapeHtml(j.filename || j.url)}</div><b>${status}</b></div>
      <div class="jobmeta">${escapeHtml(j.platform || "Auto")} · ${escapeHtml(j.message || "")} ${action}</div>
      <div class="bar"><i style="width:${Math.min(100, j.progress || 0)}%"></i></div>
      ${j.error ? `<div class="jobmeta" style="color:#ff7b9d">${escapeHtml(j.error)}</div>` : ""}
    </div>`;
  }).join("");
}
function escapeHtml(s){return String(s).replace(/[&<>"']/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"}[m]))}
refresh();
setInterval(refresh, 1500);
