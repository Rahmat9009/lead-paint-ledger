"use strict";
document.querySelectorAll("[data-carousel]").forEach(function setupCarousel(root) {
  const track = root.querySelector("[data-track]");
  const slides = [...track.children];
  const position = root.querySelector(".position");
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  let index = 0;
  let hovered = false;
  let visible = false;
  let timer;
  let start;

  function schedule() {
    clearTimeout(timer);
    // Never rotate away from a reader's open explanation, focused link or keyboard controls.
    const reading = hovered || start || root.querySelector("a:focus, :focus-visible, details[open]");
    const rotating = visible && !motion.matches && !document.hidden && !reading;
    position.setAttribute("aria-live", rotating ? "off" : "polite");
    if (rotating) timer = setTimeout(() => show(1), 9000);
  }

  function show(delta) {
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
  root.querySelector(".previous").onclick = () => show(-1);
  root.querySelector(".next").onclick = () => show(1);
  root.addEventListener("keydown", e => {
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    e.preventDefault();
    if (track.contains(document.activeElement)) root.querySelector(".next").focus();
    show(e.key === "ArrowLeft" ? -1 : 1);
  });
  root.addEventListener("focusin",schedule);
  root.addEventListener("focusout",() => queueMicrotask(schedule));
  track.addEventListener("toggle",schedule,true);
  root.addEventListener("pointerenter",e => {
    if (e.pointerType === "mouse") { hovered = true; schedule(); }
  });
  root.addEventListener("pointerleave",() => { hovered = false; schedule(); });
  track.addEventListener("pointerdown",e => {
    if (e.pointerType !== "touch") return;
    start = [e.clientX,e.clientY];
    schedule();
  });
  track.addEventListener("pointercancel",() => { start = null; schedule(); });
  track.addEventListener("pointerup",e => {
    if (!start) return;
    const dx = e.clientX-start[0], dy = e.clientY-start[1];
    start = null;
    if (Math.abs(dx)>45 && Math.abs(dx)>Math.abs(dy)*1.5) show(dx<0 ? 1 : -1);
    else schedule();
  });
  motion.addEventListener("change",schedule);
  document.addEventListener("visibilitychange",schedule);
  show(0);
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.intersectionRatio >= 0.5;
      schedule();
    },{threshold:0.5}).observe(track);
  } else {
    visible = true;
    schedule();
  }
});
