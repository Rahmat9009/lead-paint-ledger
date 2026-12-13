"use strict";
document.querySelectorAll("[data-carousel]").forEach(function setupCarousel(root) {
  const track = root.querySelector("[data-track]");
  const slides = [...track.children];
  const play = root.querySelector(".play");
  const position = root.querySelector(".position");
  const name = root.id === "studies" ? "studies" : "headlines";
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  let index = 0;
  let paused = motion.matches;
  let hovered = false;
  let visible = false;
  let timer;
  let start;

  function schedule() {
    clearTimeout(timer);
    play.hidden = motion.matches;
    play.textContent = paused ? "Play" : "Pause";
    play.setAttribute("aria-label", play.textContent + " " + name);
    position.setAttribute("aria-live", paused ? "polite" : "off");
    if (!paused && !motion.matches && visible && !hovered && !document.hidden) {
      timer = setTimeout(() => show(1), 9000);
    }
  }

  function stop() {
    paused = true;
    schedule();
  }

  function show(delta, manual = false) {
    if (manual) paused = true;
    const previous = slides[index];
    for (const detail of previous.querySelectorAll("details[open]")) detail.open = false;
    index = (index + delta + slides.length) % slides.length;
    const active = slides[index];
    for (const slide of slides) {
      slide.getAnimations().forEach(a => a.cancel());
      slide.inert = slide !== active;
      slide.setAttribute("aria-hidden", String(slide !== active));
    }
    if (delta && !motion.matches && active.animate) {
      const move = pct => ({transform:"translateX(" + pct + "%)", visibility:"visible"});
      const timing = {duration:420,easing:"ease-in-out"};
      previous.animate([move(0),move(-100*delta)],timing);
      active.animate([move(100*delta),move(0)],timing);
    }
    position.textContent = (index+1) + " / " + slides.length;
    schedule();
  }
  root.querySelector(".carousel-controls").hidden = false;
  root.classList.add("interactive");
  root.querySelector(".previous").onclick = () => show(-1,true);
  root.querySelector(".next").onclick = () => show(1,true);
  root.addEventListener("keydown", e => {
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    e.preventDefault();
    if (track.contains(document.activeElement)) root.querySelector(".next").focus();
    show(e.key === "ArrowLeft" ? -1 : 1, true);
  });
  // A pointer click focuses the button before it fires. Retain its intended action.
  let playIntent;
  play.onpointerdown = () => { playIntent = paused; };
  play.onclick = e => {
    paused = e.detail && playIntent !== undefined ? !playIntent : !paused;
    playIntent = undefined;
    schedule();
  };
  root.addEventListener("focusin",stop);
  root.addEventListener("pointerenter",e => {
    if (e.pointerType === "mouse") { hovered = true; schedule(); }
  });
  root.addEventListener("pointerleave",() => { hovered = false; schedule(); });
  track.addEventListener("pointerdown",e => {
    stop();
    start = e.pointerType === "touch" ? [e.clientX,e.clientY] : null;
  });
  track.addEventListener("pointercancel",() => { start = null; });
  track.addEventListener("pointerup",e => {
    if (!start) return;
    const dx = e.clientX-start[0], dy = e.clientY-start[1];
    start = null;
    if (Math.abs(dx)>45 && Math.abs(dx)>Math.abs(dy)*1.5) show(dx<0 ? 1 : -1,true);
  });
  motion.addEventListener("change",stop);
  document.addEventListener("visibilitychange",schedule);
  show(0);
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.intersectionRatio >= 0.5;
      schedule();
    },{threshold:0.5}).observe(track);
  } else stop();
});
